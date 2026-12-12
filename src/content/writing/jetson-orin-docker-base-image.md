---
title: 'Docker on NVIDIA Jetson Orin: What Is NVIDIA L4T Base?'
seoTitle: 'Docker on Jetson Orin: Choosing an NVIDIA L4T Base Image'
description: Choose the right Docker base image for NVIDIA Jetson Orin across JetPack 5, 6, and 7, with an L4T decision table, verified NGC tags, and a GPU smoke test.
summary: Base-image choices across JetPack 5, 6, and 7, verified NGC tags, and a GPU smoke test.
group: containers-and-linux
author: Ragesh Ramachandran
order: 6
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

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 01 · ABI boundary</p>
    <p class="diagram-heading">Why Jetson containers depend on the host’s L4T kernel and runtime</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 284" role="img" aria-labelledby="jo1-abi-contract-title jo1-abi-contract-desc">
      <title id="jo1-abi-contract-title">NVIDIA Jetson Orin container and host L4T ABI boundary</title>
      <desc id="jo1-abi-contract-desc">Inside the container sit ROS 2 nodes over matching user-space CUDA, TensorRT, and GStreamer libraries; focal NVIDIA Container Runtime bridges Tegra device nodes and Argus sockets to the host L4T kernel and drivers.</desc>
      <defs>
        <pattern id="jo1-dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.85" class="dg-dot"/></pattern>
      </defs>
      <rect width="660" height="284" class="dg-bg"/>
      <rect width="660" height="284" fill="url(#jo1-dots)" opacity="0.55"/>
      <rect x="20" y="20" width="620" height="108" rx="8" class="dg-zone"/>
      <rect x="32" y="24" width="160" height="12" rx="2" class="dg-mask"/>
      <text x="112" y="33" text-anchor="middle" class="dg-tag">CONTAINER USER SPACE</text>
      <rect x="40" y="44" width="580" height="32" rx="4" class="dg-mask"/>
      <rect x="40" y="44" width="580" height="32" rx="4" class="dg-node"/>
      <text x="330" y="64" text-anchor="middle" class="dg-name">ROS 2 perception, planning &amp; camera nodes</text>
      <rect x="40" y="84" width="580" height="32" rx="4" class="dg-mask"/>
      <rect x="40" y="84" width="580" height="32" rx="4" class="dg-node"/>
      <text x="330" y="104" text-anchor="middle" class="dg-sub">Image userland: CUDA · cuDNN · TensorRT · GStreamer / VPI</text>
      <rect x="20" y="140" width="620" height="44" rx="6" class="dg-mask"/>
      <rect x="20" y="140" width="620" height="44" rx="6" class="dg-focal"/>
      <text x="330" y="160" text-anchor="middle" class="dg-name-focal">NVIDIA Container Runtime (--runtime=nvidia) · ABI contract</text>
      <text x="330" y="176" text-anchor="middle" class="dg-sub-focal">mounts /dev/nvhost-* · /dev/nvmap · /tmp/argus_socket</text>
      <rect x="20" y="196" width="620" height="44" rx="6" class="dg-mask"/>
      <rect x="20" y="196" width="620" height="44" rx="6" class="dg-node-muted"/>
      <text x="330" y="216" text-anchor="middle" class="dg-name">Host Jetson Linux (L4T) · flashed with JetPack</text>
      <text x="330" y="232" text-anchor="middle" class="dg-sub">kernel · device tree · GPU, DLA, ISP &amp; NVENC/NVDEC drivers</text>
      <line x1="20" y1="254" x2="640" y2="254" class="dg-rule"/>
      <rect x="20" y="264" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="40" y="273" class="dg-legend">Focal: kernel-to-userland boundary</text>
      <text x="640" y="273" text-anchor="end" class="dg-callout">Container libraries must match the flashed JetPack line.</text>
    </svg>
  </div>
  <figcaption><strong>Shared kernel means shared driver expectations.</strong> Just like in <a href="/writing/linux-containers-from-scratch/">Part 1 of the container series</a>, shipping a container never replaces the Tegra kernel drivers underneath.</figcaption>
</figure>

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

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 02 · Platform generations</p>
    <p class="diagram-heading">How L4T release lines lock Ubuntu, CUDA, and ROS 2 together</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 264" role="img" aria-labelledby="jo2-jetpack-lines-title jo2-jetpack-lines-desc">
      <title id="jo2-jetpack-lines-title">Jetson Orin JetPack 5, 6, and 7 platform pairings</title>
      <desc id="jo2-jetpack-lines-desc">Three platform columns: R35 JetPack 5.1 pairs Ubuntu 20.04; R36 JetPack 6.2 pairs Ubuntu 22.04, CUDA 12.6, TensorRT 10.3, and ROS 2 Humble; focal R39 JetPack 7.2 pairs Ubuntu 24.04, CUDA 13.2, TensorRT 11.4, and ROS 2 Jazzy.</desc>
      <defs>
        <pattern id="jo2-dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.85" class="dg-dot"/></pattern>
      </defs>
      <rect width="660" height="264" class="dg-bg"/>
      <rect width="660" height="264" fill="url(#jo2-dots)" opacity="0.55"/>
      <rect x="20" y="20" width="192" height="188" rx="8" class="dg-zone"/>
      <text x="116" y="42" text-anchor="middle" class="dg-tag">R35 · JETPACK 5.1</text>
      <rect x="36" y="56" width="160" height="136" rx="6" class="dg-node-muted"/>
      <text x="116" y="82" text-anchor="middle" class="dg-name">Ubuntu 20.04</text>
      <text x="116" y="104" text-anchor="middle" class="dg-sub">Legacy Orin line</text>
      <text x="116" y="126" text-anchor="middle" class="dg-sub">l4t-jetpack:r35.4.1</text>
      <text x="116" y="148" text-anchor="middle" class="dg-sub">l4t-tensorrt:r8.5.2</text>
      <text x="116" y="172" text-anchor="middle" class="dg-sub">Pin digests &amp; migrate</text>
      <rect x="234" y="20" width="192" height="188" rx="8" class="dg-zone"/>
      <text x="330" y="42" text-anchor="middle" class="dg-tag">R36 · JETPACK 6.2</text>
      <rect x="250" y="56" width="160" height="136" rx="6" class="dg-node"/>
      <text x="330" y="82" text-anchor="middle" class="dg-name">Ubuntu 22.04</text>
      <text x="330" y="104" text-anchor="middle" class="dg-sub">CUDA 12.6 · TRT 10.3</text>
      <text x="330" y="126" text-anchor="middle" class="dg-sub">ROS 2 Humble (May 27)</text>
      <text x="330" y="148" text-anchor="middle" class="dg-sub">l4t-cuda / tensorrt</text>
      <text x="330" y="172" text-anchor="middle" class="dg-sub">(no r36.4 l4t-base!)</text>
      <rect x="448" y="20" width="192" height="188" rx="8" class="dg-zone"/>
      <text x="544" y="42" text-anchor="middle" class="dg-tag-focal">R39 · JETPACK 7.2</text>
      <rect x="464" y="56" width="160" height="136" rx="6" class="dg-focal"/>
      <text x="544" y="82" text-anchor="middle" class="dg-name-focal">Ubuntu 24.04</text>
      <text x="544" y="104" text-anchor="middle" class="dg-sub-focal">CUDA 13.2 · TRT 11.4</text>
      <text x="544" y="126" text-anchor="middle" class="dg-sub-focal">ROS 2 Jazzy (May 29)</text>
      <text x="544" y="148" text-anchor="middle" class="dg-sub">ARM SBSA multiarch</text>
      <text x="544" y="172" text-anchor="middle" class="dg-sub">Orin + Thor aligned</text>
      <line x1="20" y1="224" x2="640" y2="224" class="dg-rule"/>
      <rect x="20" y="236" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="40" y="245" class="dg-legend">Focal: Ubuntu 24.04 + ROS 2 Jazzy long-term target</text>
      <text x="640" y="245" text-anchor="end" class="dg-callout">Check /etc/nv_tegra_release first.</text>
    </svg>
  </div>
  <figcaption><strong>The BSP sets your OS clock.</strong> Check your robot's flashed <code>R35</code>, <code>R36</code>, or <code>R39</code> release before choosing either a container tag or a ROS 2 distribution.</figcaption>
</figure>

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

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 03 · Base-image selector</p>
    <p class="diagram-heading">Pick the lightest image that covers your node’s hardware path</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 276" role="img" aria-labelledby="jo3-base-selector-title jo3-base-selector-desc">
      <title id="jo3-base-selector-title">Choosing a Docker base image on Jetson Orin by hardware workload</title>
      <desc id="jo3-base-selector-desc">Routing from workload needs: CPU-only ROS nodes use slim ros-core; focal GPU compute and perception nodes use component l4t-cuda or l4t-tensorrt runtime images; CSI camera and multi-stream video pipelines use l4t-jetpack or deepstream.</desc>
      <defs>
        <pattern id="jo3-dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.85" class="dg-dot"/></pattern>
        <marker id="jo3-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" class="dg-arrow"/></marker>
        <marker id="jo3-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" class="dg-arrow-accent"/></marker>
      </defs>
      <rect width="660" height="276" class="dg-bg"/>
      <rect width="660" height="276" fill="url(#jo3-dots)" opacity="0.55"/>
      <path d="M 196,104 H 236 Q 244,104 244,96 V 60 Q 244,52 252,52 H 356" class="dg-line" marker-end="url(#jo3-arrow)"/>
      <line x1="196" y1="120" x2="356" y2="120" class="dg-line-accent" marker-end="url(#jo3-arrow-accent)"/>
      <path d="M 196,136 H 236 Q 244,136 244,144 V 180 Q 244,188 252,188 H 356" class="dg-line" marker-end="url(#jo3-arrow)"/>
      <rect x="260" y="30" width="76" height="14" rx="2" class="dg-mask"/>
      <text x="298" y="40" text-anchor="middle" class="dg-edge">NO GPU / ISP</text>
      <rect x="256" y="98" width="84" height="14" rx="2" class="dg-mask"/>
      <text x="298" y="108" text-anchor="middle" class="dg-edge-focal">CUDA / ONNX</text>
      <rect x="256" y="196" width="84" height="14" rx="2" class="dg-mask"/>
      <text x="298" y="206" text-anchor="middle" class="dg-edge">CSI / CODECS</text>
      <rect x="20" y="88" width="176" height="64" rx="6" class="dg-mask"/>
      <rect x="20" y="88" width="176" height="64" rx="6" class="dg-node"/>
      <text x="108" y="114" text-anchor="middle" class="dg-name">Robot container</text>
      <text x="108" y="132" text-anchor="middle" class="dg-sub">what hardware it uses</text>
      <rect x="356" y="28" width="284" height="48" rx="6" class="dg-mask"/>
      <rect x="356" y="28" width="284" height="48" rx="6" class="dg-node"/>
      <text x="498" y="49" text-anchor="middle" class="dg-name">ros:humble/jazzy-ros-core</text>
      <text x="498" y="65" text-anchor="middle" class="dg-sub">smallest pull for CAN, serial &amp; state</text>
      <rect x="356" y="96" width="284" height="48" rx="6" class="dg-mask"/>
      <rect x="356" y="96" width="284" height="48" rx="6" class="dg-focal"/>
      <text x="498" y="117" text-anchor="middle" class="dg-name-focal">l4t-cuda / l4t-tensorrt runtime</text>
      <text x="498" y="133" text-anchor="middle" class="dg-sub-focal">multi-stage from l4t-jetpack builder</text>
      <rect x="356" y="164" width="284" height="48" rx="6" class="dg-mask"/>
      <rect x="356" y="164" width="284" height="48" rx="6" class="dg-node"/>
      <text x="498" y="185" text-anchor="middle" class="dg-name">deepstream / l4t-jetpack</text>
      <text x="498" y="201" text-anchor="middle" class="dg-sub">pre-wired GStreamer, NVDEC &amp; Triton</text>
      <line x1="20" y1="234" x2="640" y2="234" class="dg-rule"/>
      <rect x="20" y="246" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="40" y="255" class="dg-legend">Focal: production sweet spot for GPU perception</text>
      <text x="640" y="255" text-anchor="end" class="dg-callout">Smaller runtime images pull faster over LTE.</text>
    </svg>
  </div>
  <figcaption><strong>Right-size each service.</strong> Don't ship a multi-gigabyte SDK image to run a 20 MB CAN bridge, and don't starve a TensorRT node of its matching L4T runtime.</figcaption>
</figure>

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
