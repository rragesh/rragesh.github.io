---
title: Why Your Robotics Startup Needs CI/CD From Day One
seoTitle: Why Your Robotics Startup Needs CI/CD From Day One
description: 'Why robotics startups need CI/CD from day one: what breaks with manual SSH updates, a practical five-day ROS 2 setup, and what not to overbuild early.'
summary: What breaks with manual SSH updates, a five-day ROS 2 setup, and what not to overbuild.
group: shipping-and-fleets
author: Ragesh Ramachandran
order: 3
mediumSources:
- https://medium.com/robotair/why-your-robotics-startup-needs-ci-cd-from-day-one-1db08d4ac689
- https://rragesh.medium.com/ci-cd-in-robotics-7761c7b4406b
---

You've probably lived through some version of this day.

After weeks of work, your team finishes a new version of the navigation or control stack. It ran great on the test bench. Confidence is high. Someone pushes the update to your three pilot robots before a customer visit. What could go wrong?

Minutes later, one robot won't respond to commands. Another misjudges turns. The third refuses to launch at all. Everyone scrambles onto laptops over Wi-Fi: was it a PID parameter tweak, an uncommitted Python package, a firmware mismatch, or a missing `apt` dependency? Usually it's two of those at once.

And the worst part isn't the bug. It's that going back to yesterday's working setup takes two hours of manual SSH work while everyone watches.

Early-stage robotics startups often treat CI/CD as a luxury they'll add "once we have twenty robots." Having built pipelines at Fraunhofer IPA, founded Robotair, and run delivery for more than 1,500 production robots, I believe the opposite: **day one is when CI/CD is cheapest to set up, and skipping it is one of the most expensive habits a small team can form.**

---

## Why "we'll do it by hand for now" gets expensive fast

When you only have two or three robots, logging in over SSH and running `git pull && colcon build` feels fast. What you don't see right away is the hidden tax:

- **No two robots stay identical.** One engineer installs a package on Robot 1 to fix a sensor test. Another tweaks a YAML file on Robot 2. A week later, the same Git branch behaves differently on both machines.
- **Debugging starts from guesswork.** When a robot stops moving, you lose half the afternoon figuring out *what code and config are actually on it* before you even look at the bug.
- **Only one person dares to deploy.** Releases turn into a stressful ritual owned by whoever built the workspace first.
- **Every manual fix disappears on the next reflash.** If it isn't in Git, your future self will hit the exact same bug again.

Without a repeatable build and release path, every update is a gamble.

---

## CI vs. Continuous Delivery vs. Continuous Deployment on real robots

Software teams lump "CI/CD" into one word, so let's split the three parts cleanly for robotics:

1. **Continuous Integration (CI):** every pull request builds the workspace from scratch in a clean environment and runs automated checks (linting, unit tests, launch tests). Bugs get caught in five minutes in the cloud instead of on the shop floor.
2. **Continuous Delivery:** every merged change produces a versioned, tested artifact (such as a Docker image or `.deb` package) that is ready to install on a robot whenever you choose.
3. **Continuous Deployment:** pushing every green build straight onto live robots automatically.

**For a robotics startup, automate Continuous Integration and Continuous Delivery on day one, and keep a human button press before updating a physical robot.** A robot has motors, batteries, and people standing near it. You want packaging to be automatic and activation to be deliberate.

---

## A practical five-day CI/CD setup for a small ROS 2 team

You don't need a dedicated platform team or a month off product work. If you have a ROS 2 repository in GitHub or GitLab and one test robot, you can put the core loop in place in a single week:

| Day | What to put in place | How you know it works |
| --- | --- | --- |
| **Day 1: Lock the environment in Git** | Commit your `Dockerfile` (or `pixi.toml` + `pixi.lock`), `package.xml` dependencies, launch files, and default YAML configs. Keep secrets and per-robot calibration outside the image. | A teammate clones the repo on a clean machine and builds the workspace without asking you a single setup question. |
| **Day 2: Automate PR build and tests** | Add a GitHub Actions or GitLab CI workflow that runs `rosdep`, `colcon build`, and `colcon test` on every pull request, and blocks broken merges. | Opening a PR with a broken import or failing unit test turns red within minutes and saves the test report. |
| **Day 3: Publish versioned images** | On merge to `main`, build a slim runtime container stamped with the semantic version and Git commit SHA, and push it to your registry. Never tag production robots with `:latest`. | Your bench robot pulls and runs the exact versioned image without running `colcon build` locally. |
| **Day 4: Add one real smoke check** | Add one automated check around the failure you hit most often: a launch test, a short `rosbag2` replay, or a `HEALTHCHECK` verifying a key topic publishes data. | A bad parameter change fails the check automatically instead of silently starting dead nodes. |
| **Day 5: Practice a rollback** | Keep the previous release file next to the current one on the bench robot. Deploy a broken config on purpose, then switch back to the last working version. | Someone who didn't write the pipeline can check what version is running, roll back in under a minute, and verify the robot works. |

If you want copy-pasteable code for Days 2 through 5 (including a multi-stage ROS 2 Jazzy `Dockerfile`, topic health check, and Docker Compose rollback drill), I wrote the full walkthrough in [Deploying ROS in Production: From CI to Rollback](/writing/ros-production-deployment/).

> **Tip for fast local dev:** if rebuilding heavy Docker dev containers on laptops is slowing your engineers down, look at [Pixi with RoboStack](https://rragesh.medium.com/faster-ros2-development-with-pixi-8b59ba98f32b) for fast, lockfile-pinned local builds and CI tests, then wrap that same lockfile in a thin Docker image for robot deployment.

---

## Layer your tests where they pay off

Don't try to simulate an entire warehouse in week one. Add tests in order of speed and cost:

- **Every pull request (seconds to a few minutes):** compiler warnings, `ament_flake8` / linter checks, and fast C++ or Python unit tests for pure logic.
- **Every merge or nightly build (minutes):** ROS 2 launch integration tests and replaying a short recorded MCAP / rosbag against perception or localization.
- **Before field rollout:** a cold boot and functional check on a real bench or lab robot using the exact container digest you plan to ship. Simulation catches math and logic regressions; only real hardware catches serial permissions, USB bus resets, and camera driver mismatches.

One security habit worth adding early: keep robot SSH keys and production registry credentials **out** of pull-request CI jobs, and if you hook a self-hosted runner up to test hardware, isolate it from customer networks.

---

## Four things NOT to build at a seed-stage startup

Moving fast still matters. Save your engineering hours by skipping these until the fleet actually forces your hand:

1. **Kubernetes on the robot.** For single-computer robots, Docker Compose (or Podman with systemd) plus Ansible does the job with a fraction of the complexity.
2. **A homegrown fleet management cloud.** For your first two to five robots, a clean inventory file, outbound WireGuard/Tailscale VPN, and an Ansible playbook beat spending three months building an internal web portal.
3. **A giant simulation test suite nobody maintains.** Start with one recorded failure that hurt you in real life. Add scenarios when real bugs earn them.
4. **Dashboards nobody reads.** Start with four signals: is the robot online, what exact version is it running, is disk/CPU healthy, and did the last update pass its health check?

---

## How to tell your setup is working

Watch three simple numbers across your next few releases:

- how long it takes to go from a merged PR to a tested release running on the bench;
- how often an update needs a hotfix right after deployment;
- how many minutes it takes a teammate to roll back a bad update to a working robot.

When any engineer on the team (not just the person who set up Docker) can ship a small change, verify the running commit SHA in the robot's logs, and roll back calmly if something looks off, you have a real foundation.

From there:

- Ready to wire up digest-pinned releases, ROS topic health checks, and rollback? Go to [Deploying ROS in Production: From CI to Rollback](/writing/ros-production-deployment/).
- Curious what breaks next as you grow from 1 robot to 10, 100, and 1,000? Read [Scaling Robot Fleets](/writing/scaling-robot-fleets/).
- Wondering when to turn these responsibilities into a dedicated hire? Check the [Robotics DevOps Engineer FAQ](/writing/robotics-devops-engineer/).

---

### Earlier writing

- [Why Your Robotics Startup Needs CI/CD From Day One](https://medium.com/robotair/why-your-robotics-startup-needs-ci-cd-from-day-one-1db08d4ac689) (originally published in Robotair)
- [A Robot Demo Day That Broke My Heart (And How It Changed My Deployment Strategy)](https://rragesh.medium.com/a-robot-demo-day-that-broke-my-heart-and-how-it-changed-my-deployment-strategy-7318fa285160)
- [CI/CD in Robotics](https://rragesh.medium.com/ci-cd-in-robotics-7761c7b4406b)
