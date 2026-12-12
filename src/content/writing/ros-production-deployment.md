---
title: 'Deploying ROS in Production: From CI to Rollback'
seoTitle: 'Deploying ROS 2 in Production: From CI to Rollback'
description: 'Deploy ROS 2 in production with a worked Git-to-robot release on ROS 2 Jazzy: CI build and tests, digest-pinned Docker images, health checks, and rollback.'
summary: A worked ROS 2 Jazzy release from Git to robot, with health checks and a rollback drill.
group: shipping-and-fleets
author: Ragesh Ramachandran
order: 1
mediumSources:
- https://rragesh.medium.com/the-complete-guide-to-deploying-ros-applications-in-production-07a652a2e2f8
---

It always starts simple. You boot the robot, run `ros2 launch`, and watch the nodes come up: sensors, localization, navigation, control. On one robot in the lab, with the person who wrote the code standing next to it, that feels like deployment.

Then you try to ship an update to a robot you can't touch.

Maybe someone edited a YAML parameter on the robot last week and forgot to commit it. Maybe `apt upgrade` pulled a newer package on one machine and not the others. Maybe the Wi-Fi dropped halfway through `git pull` and left the workspace broken. I learned this the hard way during a multi-robot demo at Fraunhofer IPA, where two robots started cleanly and the third refused to move because of a manual config tweak I had made the night before.

Running `ros2 launch` in a terminal is how you start nodes. Production deployment is everything around it: knowing exact versions, testing before you ship, rolling out safely, checking that the robot actually works after the update, and getting back to a working version fast when it doesn't.

This guide adapts my original [Medium guide on deploying ROS in production](https://rragesh.medium.com/the-complete-guide-to-deploying-ros-applications-in-production-07a652a2e2f8) and adds one complete, working release from Git to a test robot, including a rollback drill you can run yourself.

---

## Before you touch CI: four rules that save months later

### 1. Pick a ROS release for its support window, not its shiny features

In production, boring wins. Stick to Long-Term Support (LTS) releases and match them to the Tier 1 Ubuntu version listed in [REP 2000](https://reps.openrobotics.org/rep-2000/):

- **ROS 2 Humble** on Ubuntu 22.04 reaches end of standard support in **May 2027**. If your fleet still runs Humble (common on Jetson Orin with JetPack 6), plan your upgrade now.
- **ROS 2 Jazzy** on Ubuntu 24.04 is supported until **May 2029**.
- **ROS 2 Lyrical** targets Ubuntu 26.04 and runs until **May 2031**.

Before locking a distro, check two things: do your core packages (`Nav2`, `MoveIt 2`, vendor camera and LiDAR drivers) actually support it, and does your hardware board support that Ubuntu version? On NVIDIA Jetson, the board support package decides your Ubuntu version for you. I cover that catch in [Docker on NVIDIA Jetson Orin: What Is NVIDIA L4T Base?](/writing/jetson-orin-docker-base-image/).

### 2. Version everything, not just the source code

If you only track C++ and Python code in Git, your robots will still drift apart. Every piece that changes how the robot behaves belongs in version control:

- `package.xml` with every runtime and test dependency declared properly (if `rosdep` doesn't know about it, CI won't either);
- `.repos` files pinning exact tags or commits of external ROS repositories;
- `requirements.txt` or a `pixi.lock` file for Python packages;
- launch files, parameter YAML files, and URDFs;
- your `Dockerfile` and `compose.yaml`.

Keep **code**, **robot-type settings**, and **site-specific settings** (like maps, calibration, and `ROS_DOMAIN_ID`) separate. Bake the code into the image. Mount or inject the robot's identity and calibration at runtime.

### 3. Ship immutable artifacts, never source code

Compiling with `colcon build` directly on a production robot eats CPU, needs compilers on the machine, and can fail mid-shift if a mirror is down.

You have four common ways to ship ROS software: native `.deb` packages, Docker/Podman containers, Snaps, or full custom OS images (like Yocto or OSTree). For most teams, **Docker Compose** hits the sweet spot: the container bundles your exact userspace dependencies, leaves the host OS clean, and lets you switch back to the previous image in seconds.

Two habits matter most with containers:

1. **Multi-stage builds.** Build and test in a fat builder image, then copy only `/ws/install` into a slim runtime image (`ros-core`). Smaller images pull faster over weak site Wi-Fi.
2. **Never deploy `:latest`.** Give every build a human version (`0.1.0`) plus the Git commit SHA, and pin your deployment file to the image's `sha256` digest. Tags can be overwritten. Digests cannot.

### 4. "Container running" is not "robot healthy"

`docker ps` showing `Up 2 minutes` only tells you the Linux process hasn't exited yet. In ROS 2, a node can stay alive while publishing nothing because a camera failed to open, a parameter was wrong, or a QoS mismatch silently blocked messages.

Your rollout check has to ask a ROS question, not just a Linux question: *are the expected nodes up, and are critical topics carrying fresh messages?*

---

## One worked release: from Git commit to rollback drill

Let's walk through a minimal but real release loop you can run end to end on one machine or a bench robot.

> **Environment checked against (December 11, 2026):**
> - **ROS distribution & container OS:** ROS 2 Jazzy Jalisco (`ros:jazzy-ros-base` for build/test and `ros:jazzy-ros-core` for runtime, running Ubuntu 24.04.5 LTS).
> - **Host OS & runtime:** Ubuntu 26.04.1 LTS, Docker Engine `29.10.1`, Docker Compose `v5.8.1`.
> - **Hardware:** `x86_64` laptop/bench PC (Intel Core i5-8265U). For ARM64 boards like Raspberry Pi or Jetson Orin, build for `linux/arm64` (and on Jetson, swap the base image per the [Jetson L4T guide](/writing/jetson-orin-docker-base-image/)).

### Step 1: Create the ROS 2 package and unit tests in Git

We'll build a tiny `fleet_heartbeat` package. It reads the robot's ID, software version, and Git commit SHA, logs them on startup, and publishes them on `/fleet/heartbeat` at a configurable rate (`publish_hz`). If `publish_hz` is zero or negative, it refuses to start.

```bash
mkdir -p ros2-release-demo/src
cd ros2-release-demo
git init

docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/ws" -w /ws/src ros:jazzy-ros-base \
  bash -lc "source /opt/ros/jazzy/setup.bash && \
    ros2 pkg create --build-type ament_python --license Apache-2.0 \
    --node-name heartbeat fleet_heartbeat --dependencies rclpy std_msgs"
```

Replace `src/fleet_heartbeat/fleet_heartbeat/heartbeat.py` with the node:

```python
"""Publish robot identity and release metadata on /fleet/heartbeat."""

import os

import rclpy
from rclpy.node import Node
from std_msgs.msg import String


def format_heartbeat(robot_id: str, version: str, git_sha: str) -> str:
    """Format a one-line release heartbeat string."""
    if not robot_id or not version:
        raise ValueError('robot_id and version are required')
    return f'robot={robot_id} version={version} sha={git_sha}'


class HeartbeatNode(Node):
    """Minimal ROS 2 heartbeat node for release verification."""

    def __init__(self) -> None:
        super().__init__('fleet_heartbeat')
        self.declare_parameter('publish_hz', 2.0)
        hz = float(self.get_parameter('publish_hz').value)
        if hz <= 0.0:
            raise ValueError(f'publish_hz must be > 0, got {hz}')
        self.payload = format_heartbeat(
            os.environ.get('ROBOT_ID', 'bench-01'),
            os.environ.get('APP_VERSION', 'dev'),
            os.environ.get('GIT_SHA', 'unknown'),
        )
        self.pub = self.create_publisher(String, '/fleet/heartbeat', 10)
        self.timer = self.create_timer(1.0 / hz, self.tick)
        self.get_logger().info(self.payload)

    def tick(self) -> None:
        """Publish the active release payload."""
        msg = String()
        msg.data = self.payload
        self.pub.publish(msg)


def main() -> None:
    """Start the heartbeat node."""
    rclpy.init()
    node = HeartbeatNode()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
```

Add a unit test in `src/fleet_heartbeat/test/test_heartbeat.py`:

```python
"""Unit tests for release heartbeat formatting."""

from fleet_heartbeat.heartbeat import format_heartbeat
import pytest


def test_format_heartbeat() -> None:
    """Include robot ID, release version, and Git commit SHA."""
    expected = 'robot=amr-01 version=0.1.0 sha=abc1234'
    assert format_heartbeat('amr-01', '0.1.0', 'abc1234') == expected


def test_rejects_empty_identity() -> None:
    """Fail fast when robot_id or version is blank."""
    with pytest.raises(ValueError):
        format_heartbeat('', '0.1.0', 'abc1234')
```

Notice the single quotes and docstrings: ROS 2's default `colcon test` suite runs `ament_flake8` and `ament_pep257` alongside `pytest`. Catching style and unit failures inside the build means broken code never produces a release image.

### Step 2: Build, test, and stamp an identifiable image

Create a multi-stage `Dockerfile` in `ros2-release-demo/Dockerfile`:

```dockerfile
FROM ros:jazzy-ros-base AS builder
SHELL ["/bin/bash", "-c"]
WORKDIR /ws
COPY src ./src
RUN source /opt/ros/jazzy/setup.bash \
 && colcon build --event-handlers console_direct+ \
 && colcon test --event-handlers console_direct+ \
 && colcon test-result --verbose

FROM ros:jazzy-ros-core AS runtime
SHELL ["/bin/bash", "-c"]
ARG APP_VERSION=dev
ARG GIT_SHA=unknown
ENV APP_VERSION=${APP_VERSION} \
    GIT_SHA=${GIT_SHA}
LABEL org.opencontainers.image.version=${APP_VERSION} \
      org.opencontainers.image.revision=${GIT_SHA}
WORKDIR /app
COPY --from=builder /ws/install /app/install
HEALTHCHECK --interval=5s --timeout=4s --start-period=5s --retries=2 \
  CMD bash -c "source /opt/ros/jazzy/setup.bash && source /app/install/setup.bash && timeout 3 ros2 topic echo --once /fleet/heartbeat | grep -q 'version='"
CMD ["bash", "-c", "source /opt/ros/jazzy/setup.bash && source /app/install/setup.bash && exec ros2 run fleet_heartbeat heartbeat --ros-args -p publish_hz:=${PUBLISH_HZ:-2.0}"]
```

Three details do most of the heavy lifting here:

1. **Tests gate the build.** If `colcon test-result --verbose` reports a single failure, `docker build` stops and no runtime image is created.
2. **Every robot knows what it is running.** `APP_VERSION` and `GIT_SHA` are baked into OCI image labels *and* logged on `/fleet/heartbeat`. You never have to guess whether robot 7 actually pulled the update.
3. **The `HEALTHCHECK` reads a live ROS 2 topic.** The container only turns `healthy` when `/fleet/heartbeat` is actively publishing messages.

Now add `compose.yaml`:

```yaml
services:
  heartbeat:
    image: ${APP_IMAGE}
    network_mode: host
    restart: unless-stopped
    environment:
      ROBOT_ID: ${ROBOT_ID:-amr-bench-01}
      ROS_DOMAIN_ID: "42"
      PUBLISH_HZ: ${PUBLISH_HZ:-2.0}
```

Commit everything and build release `0.1.0` (in CI, GitHub Actions or GitLab CI runs these exact lines and pushes to your registry):

```bash
git add .
git commit -m "feat(heartbeat): add ROS 2 heartbeat node and healthcheck"
GIT_SHA=$(git rev-parse --short HEAD)

docker build \
  --build-arg APP_VERSION=0.1.0 \
  --build-arg GIT_SHA="$GIT_SHA" \
  -t robot-heartbeat:0.1.0 .
```

When you push to a registry (`ghcr.io`, ECR, Harbor), grab the immutable repo digest (`registry/org/robot-heartbeat@sha256:...`). On a local bench without a registry, grab the local image `sha256` ID:

```bash
IMAGE_ID=$(docker image inspect --format '{{.Id}}' robot-heartbeat:0.1.0)
mkdir -p releases/0.1.0
cat > releases/0.1.0/release.env <<EOF
APP_IMAGE=${IMAGE_ID}
ROBOT_ID=amr-bench-01
PUBLISH_HZ=2.0
EOF
```

That tiny `release.env` file is your **release record**: it pairs the exact image digest with the exact configuration that was tested with it.

### Step 3: Deploy and verify rollout health

Deploy `0.1.0` on the test robot and tell Docker Compose to wait for the ROS 2 health check to pass:

```bash
docker compose --project-name robot-app \
  --env-file releases/0.1.0/release.env \
  up -d --wait --wait-timeout 30
```

Check both the container health state and the ROS output:

```bash
docker inspect --format '{{.State.Health.Status}}' robot-app-heartbeat-1
# healthy

docker logs --tail 5 robot-app-heartbeat-1
# [INFO] [...] [fleet_heartbeat]: robot=amr-bench-01 version=0.1.0 sha=d5bd74c
```

### Step 4: Run the rollback drill before you trust the pipeline

Never wait for a real customer outage to find out whether rollback works. Let's stage a bad `0.2.0` release where someone misconfigured `PUBLISH_HZ=0.0`:

```bash
mkdir -p releases/0.2.0
cat > releases/0.2.0/release.env <<EOF
APP_IMAGE=${IMAGE_ID}
ROBOT_ID=amr-bench-01
PUBLISH_HZ=0.0
EOF

docker compose --project-name robot-app \
  --env-file releases/0.2.0/release.env \
  up -d --wait --wait-timeout 15
# container robot-app-heartbeat-1 is unhealthy (exit code 1)
```

`docker compose up --wait` exits non-zero because `/fleet/heartbeat` never came online. Whether an engineer ran this by hand or an Ansible playbook / OTA agent ran it, that non-zero exit is your trigger to stop and roll back to the last known-good release folder:

```bash
docker compose --project-name robot-app \
  --env-file releases/0.1.0/release.env \
  up -d --wait --wait-timeout 30

docker inspect --format '{{.State.Health.Status}}' robot-app-heartbeat-1
# healthy
```

In under ten seconds, the robot is back on `0.1.0` with the exact configuration that worked before, without rebuilding anything or touching the internet. Clean up the bench container when you're done with `docker compose --project-name robot-app down`.

> **One warning on rollbacks:** rolling back a container only rolls back the application and its config file. If `0.2.0` migrated a local SQLite database, overwrote a saved map format, or flashed new motor-controller firmware, `0.1.0` might start up and fail to read the new files. Keep persistent robot data versioned separately, and know where your app update stops and your OS update begins. I map those layers in [The Production Linux Stack for Robotics and Physical AI](/writing/production-linux-stack-robotics/).

---

## Taking this from one bench robot to a real fleet

Once that single-robot loop works without drama, scaling it out is mostly discipline:

1. **Test in layers before touching the field.** Unit and lint checks run on every pull request. Launch tests and recorded bag replays catch interface and perception regressions. A hardware-in-the-loop (HIL) bench catches serial, camera, and cold-boot bugs that simulation never sees.
2. **Roll out in rings, not all at once.** Group robots into `staging` (your lab robots), `canary` (one or two low-risk field units per hardware revision), and `production`. Promote the *exact same image digest* from one ring to the next. Don't rebuild between stages.
3. **Separate downloading from restarting.** Pull the new image in the background while the robot works, `--pull never` when switching over, and only restart the stack when the robot is docked or idle inside an agreed maintenance window. (Skip "blue/green" two-container tricks on a single robot if both containers try to grab `/dev/ttyUSB0` or publish to `/cmd_vel` at the same time.)
4. **Watch the fleet in one place.** At Fraunhofer IPA's Better Factory ([watch the ROSCon India 2023 talk](/talks/roscon-india-2023/)), we combined GitHub Actions, Docker, and Ansible with Prometheus and Grafana to track container state, CPU, memory, and disk across our edge units. On the 1,500+ robot fleet I later helped run, tagging every metric and log with robot ID, site, hardware revision, and software version let us spot a bad release on three canary robots before 1,497 others ever saw it.

---

## Where to go next

If you're still deploying over SSH from a README, don't try to build a full fleet platform this month. Start by putting your ROS workspace into a multi-stage Dockerfile, stamping the Git SHA into the logs, and running one rollback drill with a teammate who didn't write the script.

- Starting with your first one or two prototypes? Read [Why Your Robotics Startup Needs CI/CD From Day One](/writing/robotics-startup-ci-cd/).
- New to container images and runtimes? Start with [Linux containers without Docker](/writing/linux-containers-from-scratch/), then see [how Kubernetes works](/writing/kubernetes-from-scratch/) when you need to run replaceable copies across machines.
- Planning what changes past the pilot? See [Scaling Robot Fleets: What Breaks at 1, 10, 100, and 1,000](/writing/scaling-robot-fleets/).
- Deploying on NVIDIA hardware? Check [Docker on NVIDIA Jetson Orin: What Is NVIDIA L4T Base?](/writing/jetson-orin-docker-base-image/).

---

### References

- Earlier Medium edition: [The Complete Guide to Deploying ROS Applications in Production](https://rragesh.medium.com/the-complete-guide-to-deploying-ros-applications-in-production-07a652a2e2f8)
- Talk & case study: [DevOps for Robotics at ROSCon India 2023](/talks/roscon-india-2023/)
- ROS 2 target platforms: [REP 2000 — ROS 2 Releases and Target Platforms](https://reps.openrobotics.org/rep-2000/)
- Docker Compose health wait: [`docker compose up` reference](https://docs.docker.com/reference/cli/docker/compose/up/)
