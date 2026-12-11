---
title: 'Docker on NVIDIA Jetson Orin: What Is NVIDIA L4T Base?'
seoTitle: 'Docker on Jetson Orin: Choosing an NVIDIA L4T Base Image'
description: Choose the right Docker base image for NVIDIA Jetson Orin across JetPack 5, 6, and 7, with an L4T decision table, verified NGC tags, and a GPU smoke test.
summary: Base-image choices across JetPack 5, 6, and 7, verified NGC tags, and a GPU smoke test.
group: containers-and-linux
author: Ragesh Ramachandran
order: 4
mediumSources:
- https://rragesh.medium.com/docker-on-nvidia-jetson-orin-the-right-docker-base-image-for-reliable-robots-2220fe5d6bc2
- https://rragesh.medium.com/what-is-nvidia-l4t-base-and-why-matters-for-robotics-on-jetson-28017b1a181a
---

We build and ship real robots on NVIDIA Jetson Orin. Not dev kits sitting on a lab bench. Actual robots that move in messy warehouses and factories, with customers expecting them to run all day. In that setting, small container decisions either pay off in stability or come back as late-night field calls.

One question looks harmless at first: **which Docker base image should we use on Jetson Orin?** A plain `ubuntu:22.04` or `ros:humble` ARM64 image, or NVIDIA's own Jetson images?

Early on, I treated that as a minor DevOps detail. Today, I treat it as a **reliability decision**.

This guide combines two of my earlier Medium posts ([*Docker on NVIDIA Jetson Orin*](https://rragesh.medium.com/docker-on-nvidia-jetson-orin-the-right-docker-base-image-for-reliable-robots-2220fe5d6bc2) and [*What Is NVIDIA L4T Base?*](https://rragesh.medium.com/what-is-nvidia-l4t-base-and-why-matters-for-robotics-on-jetson-28017b1a181a)) and adds a base-image decision table, updated JetPack 5/6/7 tag notes, and a GPU smoke test you can run before promoting an image to your fleet.

> **Compatibility & verification note (checked December 11, 2026):** All container repository names, tags, and JetPack/Jetson Linux version pairings below were verified directly against [NVIDIA's JetPack Archive](https://developer.nvidia.com/embedded/jetpack-archive) and the live `nvcr.io/nvidia/*` container registry on December 11, 2026. The container architecture comes from production Jetson Orin deployments on JetPack 6 (`L4T r36.x`); the shell commands below were syntax-checked on Ubuntu Linux (`bash -n`) and should be run directly on your target Jetson Orin module and carrier board before release.

---

## Jetson isn't "just another ARM64 Ubuntu box"

On paper, Jetson Orin runs Ubuntu on ARM64, so it's tempting to think: *"I'll pull `ubuntu:22.04` for `aarch64`, install CUDA and ROS 2, and ship it."*

On x86 servers, the host GPU driver is fairly forgiving of variations in container userland. Jetson is different. It is a tightly coupled **appliance stack**:

- **Jetson Linux (L4T, Linux for Tegra):** NVIDIA's board support package (BSP), covering the bootloader, Linux kernel, device tree, firmware, and low-level drivers for the integrated GPU, DLA, ISP, NVENC/NVDEC, and CSI cameras.
- **JetPack:** NVIDIA's full SDK release built on a specific L4T version, locking together matching versions of CUDA, cuDNN, TensorRT, VPI, Multimedia API, and GStreamer plugins.

When you flash a Jetson Orin with a given JetPack release, you lock in an ABI contract between the host kernel drivers and the user-space libraries inside your container. If your container brings a mismatched CUDA, TensorRT, or multimedia userland, you don't get "slightly slower FPS." You get:

- CUDA calls that fail at initialization with cryptic driver errors;
- TensorRT engines that build in CI and crash on the robot;
- CSI or GStreamer camera pipelines that stream cleanly on the host and deliver zero frames inside Docker.

---

## What `l4t-base` actually is, and two traps that catch teams out

Historically, almost every Jetson tutorial started with a line like:

```bash
docker run --runtime nvidia nvcr.io/nvidia/l4t-base:r36.2.0
```

`nvcr.io/nvidia/l4t-base` is NVIDIA's minimal container layer built from a subset of the L4T root filesystem (multimedia plumbing, GStreamer, camera libraries, Vulkan/3D, and Wayland/Weston support). The host runs the real L4T kernel and drivers; at `docker run --runtime nvidia`, the NVIDIA Container Runtime exposes Tegra device nodes (`/dev/nvhost-*`, `/dev/nvmap`) and platform libraries to the container.

Before you copy-paste an `l4t-base` tag into a new `Dockerfile`, watch out for **two major shifts in NVIDIA's catalog** (verified December 2026):

1. **Since L4T `r34.1` (JetPack 5.0), `l4t-base` does NOT include or host-mount CUDA, cuDNN, or TensorRT.** Older JetPack 4 (`r32.x`) containers used to mount CUDA and TensorRT straight off the host filesystem. On JetPack 5, 6, and 7, your container image must carry its own matching user-space CUDA/TensorRT libraries (or inherit from an image that does).
2. **`nvcr.io/nvidia/l4t-base` and `l4t-ml` stopped publishing new tags after `r36.2.0` (JetPack 6.0 DP).** If your robot runs JetPack 6.1 or 6.2 (`L4T 36.4.x` / `36.5.x`) and you run `docker pull nvcr.io/nvidia/l4t-base:r36.4.0`, it will fail with `manifest unknown`. Starting in JetPack 6, NVIDIA decoupled the Jetson AI compute stack from minor BSP updates and shifted to:
   - **`nvcr.io/nvidia/l4t-jetpack`** (tags through `r36.4.0`) for full dev/build stacks;
   - **component-versioned runtime images** like `nvcr.io/nvidia/l4t-cuda:12.6.11-runtime` and `nvcr.io/nvidia/l4t-tensorrt:r10.3.0-runtime` (matching JetPack 6.2.x's CUDA 12.6 and TensorRT 10.3);
   - **multi-architecture / SBSA images** on **JetPack 7.2.x (`L4T 39.2.x`, Ubuntu 24.04, CUDA 13.2, TensorRT 11.4)**, which brought Jetson Orin onto the same Ubuntu 24.04 / ARM SBSA-aligned container model as Jetson Thor (for example `nvcr.io/nvidia/deepstream:9.1-triton-multiarch` and standard multi-arch CUDA/Triton images rather than `r39.x` `l4t-base` tags).

That's why guessing tag names from an old blog post wastes afternoons. Always check the host first, then check what actually exists on NGC.

---

## Step 1: Check what your Jetson Orin host is actually running

Run these four read-only commands **on the Jetson host** (not inside an existing container):

```bash
head -n 1 /etc/nv_tegra_release
dpkg-query -W -f='${Package} ${Version}\n' nvidia-l4t-core
uname -m
grep '^VERSION=' /etc/os-release
```

Map that output to your platform line (dates & versions verified December 2026):

- **`R35` (e.g., `35.4.1` – `35.7.0`) → JetPack 5.1.x:** Ubuntu 20.04 host. Native ROS 2 Foxy/Humble era; most active Orin fleets have migrated or are migrating off this line.
- **`R36` (e.g., `36.3.0` – `36.5.2`) → JetPack 6.0 – 6.2.3:** Ubuntu 22.04 host, Kernel 5.15. JetPack 6.2.3 pairs `L4T 36.5.2` with CUDA `12.6`, cuDNN `9.3`, TensorRT `10.3`, and VPI `3.2`. Matches **ROS 2 Humble** (Tier 1 on 22.04; EOL May 2027).
- **`R39` (e.g., `39.2` – `39.2.2`) → JetPack 7.2 – 7.2.2:** Ubuntu 24.04 host, Kernel 6.8 (supports Jetson Orin family starting with 7.2, alongside Thor). JetPack 7.2.2 pairs `L4T 39.2.2` with CUDA `13.2.2`, cuDNN `9.20`, TensorRT `11.4.1`, and Container Toolkit `1.19.1`. Matches **ROS 2 Jazzy** (Tier 1 on 24.04; EOL May 2029).

Write down your carrier board and camera type too (USB V4L2 vs. MIPI CSI / GMSL via `nvarguscamerasrc`). Two "Orin NX" robots on different carrier boards do not run the same device tree.

---

## Decision table: which Docker base image to pick on Jetson Orin

Treat NVIDIA's images as your **platform boundary**. Put your differentiation (ROS 2 nodes, perception, planning, and fleet glue) above that line, not below it.

| Robot workload | Host JetPack line | Base image to start from (verified `nvcr.io` tags, Dec 2026) | Why choose it / what to watch |
| --- | --- | --- | --- |
| **CPU-only ROS 2 node** (state machine, fleet agent, CAN/serial bridge, Foxglove bridge) | JetPack 6 (`R36`) or JetPack 7 (`R39`) | Official `ros:humble-ros-core` (`R36`) or `ros:jazzy-ros-core` (`R39`) (`linux/arm64`) | Smallest and simplest when the container never touches GPU, CUDA, ISP, or hardware video codecs. |
| **CUDA C++ / Python compute + ROS 2** (point-cloud filtering, custom GPU kernels) | JetPack 6.2.x (`R36.4`–`R36.5`) | `nvcr.io/nvidia/l4t-cuda:12.6.11-runtime` *(use `l4t-jetpack:r36.4.0` as the `builder` stage if you need `nvcc`)* | Gives you a slim CUDA 12.6 runtime aligned with JetPack 6.2 without shipping compilers to the robot. |
| **TensorRT / ONNX perception node** (YOLO, segmentation, depth) | JetPack 6.2.x (`R36.4`–`R36.5`) | `nvcr.io/nvidia/l4t-tensorrt:r10.3.0-runtime` *(build stage: `l4t-jetpack:r36.4.0`)* | Matches JetPack 6.2's TensorRT 10.3. Build `.engine` files on the target Orin model and TensorRT version; engines are not portable across GPU architectures or TensorRT releases. |
| **Full bring-up / mixed perception + multimedia** (CUDA + TensorRT + VPI + GStreamer / CSI cameras) | JetPack 6.x (`R36.3`–`R36.5`) | `nvcr.io/nvidia/l4t-jetpack:r36.4.0` *(or `l4t-base:r36.2.0` on early `R36.2` units)* | Batteries included. Heavy for cellular OTA, so use it to get camera + GPU pipelines working fast, then strip down or multi-stage once requirements stabilize. |
| **Multi-stream video / RTSP / GMSL analytics** | JetPack 6.2.x (`R36`) or JetPack 7.2.x (`R39`) | `nvcr.io/nvidia/deepstream:7.1-triton-multiarch` (`JP 6.2`) or `nvcr.io/nvidia/deepstream:9.1-triton-multiarch` (`JP 7.2`) | Pre-wired for hardware NVDEC/NVENC, GStreamer zero-copy buffers, and Triton inference. |
| **Legacy JetPack 5 fleets** (`R35.2`–`R35.7`) | JetPack 5.1.x (`R35`) | `nvcr.io/nvidia/l4t-jetpack:r35.4.1`, `l4t-ml:r35.2.1-py3`, or `l4t-tensorrt:r8.5.2-runtime` | Pin existing working digests in your private registry so old field robots stay reproducible while you plan a JetPack 6 or 7 upgrade. |

Our rule in production is simple:

> **Start from NVIDIA's matching image → add ROS 2 and your app in a multi-stage build → pin the digest in your own registry.**  
> **Never start from a generic `aarch64` Ubuntu image and try to reinvent JetPack inside a Dockerfile.**

---

## Step 2: Run a real GPU and multimedia smoke test on the Orin

Pulling an image and seeing `uname -m` print `aarch64` proves almost nothing, because any ARM64 container shares the host kernel. And on Tegra/Orin systems (especially JetPack 5 and 6), checking for `nvidia-smi` is a classic false alarm because integrated Tegra GPUs historically used Tegra device nodes and `tegrastats` rather than desktop PCIe `nvidia-smi` workflows.

Instead, test the exact hardware paths your robot relies on. Save this as `jetson-smoke-test.sh` and run it **on your target Jetson Orin** against the candidate image before deploying to a fleet:

```bash
#!/usr/bin/env bash
set -euo pipefail

# Example for JetPack 6.2.x (L4T 36.4.x / 36.5.x):
IMAGE="${1:-nvcr.io/nvidia/l4t-tensorrt:r10.3.0-runtime}"

echo "=== 1. Host L4T check ==="
head -n 1 /etc/nv_tegra_release
dpkg-query -W -f='${Package} ${Version}\n' nvidia-l4t-core

echo "=== 2. Pull and record immutable digest ==="
docker pull "$IMAGE"
docker image inspect --format 'Arch={{.Os}}/{{.Architecture}} Digest={{index .RepoDigests 0}}' "$IMAGE"

echo "=== 3. Tegra device nodes + CUDA runtime smoke test ==="
docker run --rm --runtime=nvidia "$IMAGE" python3 - <<'PY'
import ctypes, glob, sys

nodes = glob.glob('/dev/nvhost-*') + glob.glob('/dev/nvmap*')
print(f'Tegra device nodes mounted: {len(nodes)}')
if not nodes:
    sys.exit('FAIL: No /dev/nvhost-* or /dev/nvmap nodes inside container. Check --runtime=nvidia.')

cudart = ctypes.CDLL('libcudart.so')
count = ctypes.c_int(0)
err = cudart.cudaGetDeviceCount(ctypes.byref(count))
if err != 0 or count.value < 1:
    sys.exit(f'FAIL: cudaGetDeviceCount returned err={err}, count={count.value}')
print(f'PASS: CUDA runtime sees {count.value} Jetson GPU(s).')
PY

echo "=== 4. Optional TensorRT CLI check (if trtexec is installed) ==="
docker run --rm --runtime=nvidia "$IMAGE" bash -lc '
  if command -v /usr/src/tensorrt/bin/trtexec >/dev/null 2>&1; then
    /usr/src/tensorrt/bin/trtexec --shapes=input:1x3x224x224 --fp16 --skipInference --help >/dev/null
    echo "PASS: trtexec binary loads cleanly."
  else
    echo "INFO: trtexec not present in slim runtime image (expected unless devel/jetpack image)."
  fi
'
```

If your robot uses **CSI cameras (`nvarguscamerasrc`)** or **GStreamer hardware encoding**, add one more check for the Argon/ISP daemon socket (`/tmp/argus_socket` mounted from the host when using CSI cameras) and verify `gst-inspect-1.0 nvvidconv` inside the container. When we moved our robot camera containers onto NVIDIA's L4T-aligned images with explicit device/socket mounts, *"it works on the host, but fails inside Docker"* disappeared overnight.

---

## Fast troubleshooting when the container starts and the workload fails

- **`exec format error`:** You built on an x86 laptop or CI runner without `--platform linux/arm64` (`docker buildx`), and pushed an `amd64` binary to an ARM64 Orin.
- **CUDA error `35` (driver insufficient for runtime) or `999`:** Either `--runtime=nvidia` is missing from `docker run` / `compose.yaml` (`runtime: nvidia`), or the container's CUDA major/minor version is newer than the host's JetPack driver supports.
- **TensorRT `IRuntime::deserializeCudaEngine` fails on startup:** The `.engine` plan file was built on a different TensorRT version or a different GPU (for example Orin AGX vs. Orin Nano). Build or cache the engine per hardware SKU + TensorRT version.
- **USB camera works, CSI camera delivers black or zero frames:** USB cameras use standard `/dev/video*` (`V4L2`). MIPI CSI cameras go through NVIDIA's ISP and usually need `-v /tmp/argus_socket:/tmp/argus_socket` plus matching L4T multimedia libraries.
- **Works on Orin #1, crashes on Orin #2:** Run the Step 1 host commands on both robots. Nine times out of ten, one unit is on `L4T 36.3` and the other was flashed with `36.4.4`, or a carrier-board BSP patch differs.

---

## Takeaway: treat the L4T pairing as part of your release record

On Jetson Orin, JetPack *is* the platform. The container base image is part of your hardware contract.

For every Jetson robot cohort, record the module + carrier board, exact `L4T` version, Docker base tag and `sha256` digest, and required `--device` / runtime mounts together. Once that foundation is solid, promote and roll back the image using the same workflow covered in [Deploying ROS in Production: From CI to Rollback](/writing/ros-production-deployment/). And if you're weighing Jetson Linux against Yocto (`meta-tegra`) or immutable OS platforms, see [The Production Linux Stack for Robotics and Physical AI](/writing/production-linux-stack-robotics/).

In robotics, boring infrastructure is a competitive advantage. Pick the supported NVIDIA base, prove the GPU path with a 30-second smoke test, and spend your energy on your robot's actual autonomy stack.

---

### References & earlier writing

- Earlier Medium posts combined here: [Docker on NVIDIA Jetson Orin: The Right Docker Base Image for Reliable Robots](https://rragesh.medium.com/docker-on-nvidia-jetson-orin-the-right-docker-base-image-for-reliable-robots-2220fe5d6bc2) · [What Is NVIDIA L4T Base, and Why Matters for Robotics on Jetson](https://rragesh.medium.com/what-is-nvidia-l4t-base-and-why-matters-for-robotics-on-jetson-28017b1a181a)
- NVIDIA version matrix: [JetPack Archive](https://developer.nvidia.com/embedded/jetpack-archive) · [JetPack 6.2.3 SDK notes](https://developer.nvidia.com/embedded/jetpack-sdk-623) · [JetPack 7.2.2 SDK notes](https://developer.nvidia.com/embedded/jetpack/downloads/archive-7.2.2)
- NVIDIA NGC containers: [`l4t-base`](https://catalog.ngc.nvidia.com/orgs/nvidia/containers/l4t-base) · [`l4t-jetpack`](https://catalog.ngc.nvidia.com/orgs/nvidia/containers/l4t-jetpack) · [`l4t-cuda`](https://catalog.ngc.nvidia.com/orgs/nvidia/containers/l4t-cuda) · [`l4t-tensorrt`](https://catalog.ngc.nvidia.com/orgs/nvidia/containers/l4t-tensorrt)
