---
title: The Production Linux Stack for Robotics and Physical AI
seoTitle: The Production Linux Stack for Robotics and Physical AI
description: A neutral 2026 map of the production Linux stack for robotics and physical AI, from board support and OS choices to OTA recovery, fleets, and EU rules.
summary: A neutral map from board support and OS choices to OTA recovery, fleet tooling, and EU rules.
group: containers-and-linux
author: Ragesh Ramachandran
order: 7
mediumSources:
- https://rragesh.medium.com/the-production-linux-stack-for-robotics-and-physical-ai-74f5457dd438
---

Every robotics team reaches the same moment. The robot works, the demo went well, and a customer wants fifty more. Then someone asks: *"What will we actually run on these robots in the field, and how will we update them?"*

The chips and AI models are ready. The hard part is the layer in between: the operating system, how updates reach the robot, and the tools that turn a Git commit into software on a robot you can't touch. This is where projects quietly fall behind.

This post maps that layer, from the hardware up to fleet management and the new security rules. It is **not** a recommendation, and near the end I explain why.

> **Disclosure.** Nobody paid for this post. I'm a founder of Robotair, which is listed below like everything else. I checked the facts in November–December 2026, and this area changes fast. Check each vendor's current docs before you buy.
>
> This post started as a response to Peridio's page, [*Avocado OS vs the Alternatives*](https://www.peridio.com/compare/avocado-os-vs-alternatives). It's well researched, and it's written by one vendor about its own product. I wanted a neutral map with no product in the middle.

---

## A few words you'll see

- **BSP (board support package):** the chip maker's low-level software (kernel, bootloader, and drivers) that makes Linux run on the hardware.
- **OTA update:** updating a robot's software over the network.
- **Mutable and immutable:** on a mutable system, you can change files on the running robot. On an immutable one, system files are read-only and only change when you install a whole new version.
- **A/B update:** the robot keeps two copies of its system. It updates the copy it isn't using, then switches over. If the new copy fails, it switches back.
- **SBOM:** a list of every software component in a release.
- **ROS Tier 1 and Tier 3:** Tier 1 platforms get official, tested ROS binary packages. Tier 3 means community support, usually building ROS from source.

---

## Why this matters now

If your robots run ROS 2 on Ubuntu, several deadlines arrive close together:

- **December 2026:** ROS 2 Kilted stops getting updates.
- **20 January 2027:** the [EU Machinery Regulation](https://single-market-economy.ec.europa.eu/sectors/mechanical-engineering/machinery_en) starts to apply. For the first time, machine law requires you to protect safety-related software, show which version is installed, and log every change.
- **May 2027:** [ROS 2 Humble](https://docs.ros.org/en/humble/Releases.html) stops getting updates, and Ubuntu 22.04 leaves standard support around then. Many field robots run this pair today, including Jetson Orin robots on JetPack 6.
- **11 December 2027:** the [EU Cyber Resilience Act (CRA)](https://digital-strategy.ec.europa.eu/en/policies/cra-reporting) applies in full, including security updates for a support period you state up front. Its reporting rule already applies: since September 2026, actively exploited security holes and serious incidents must be reported, with a first warning within 24 hours.
- **May 2029 and May 2031:** ROS 2 Jazzy, then Lyrical, stop getting updates.

There's a catch on Jetson. JetPack 7.2 moved Orin to Ubuntu 24.04, which matches Jazzy. Lyrical, the newest long-term ROS 2 release, is Tier 1 only on [Ubuntu 26.04](https://ubuntu.com/project/docs/release-team/list-of-releases/), so on 24.04 you build it from source.

Many teams will change platforms in the next 18 months, planned or not. Better to choose on purpose.

---

## A stack is not a product

Many comparisons put products that do different jobs into the same table. Mender, balena, and Memfault don't replace each other. Each solves a different part of the problem. So think in layers, from bottom to top:

- **Layer 0:** Chip and BSP
- **Layer 1:** Operating system
- **Layer 2:** Image build
- **Layer 3:** Application packaging
- **Layer 4:** Update mechanism on the robot
- **Layer 5:** Fleet management
- **Layer 6:** Monitoring and remote access
- **Layer 7 (spanning every layer):** Security, rules, and long-term support

Most products cover two to four of these layers. For each option, write down which layers it handles, which it leaves to you, and which it expects you to do *its* way.

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 01 · Reference architecture</p>
    <p class="diagram-heading">Seven horizontal stack layers—and one compliance pillar across them all</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 344" role="img" aria-labelledby="pl1-stack-layers-title pl1-stack-layers-desc">
      <title id="pl1-stack-layers-title">Eight-layer production Linux stack for robotics and physical AI</title>
      <desc id="pl1-stack-layers-desc">Layers 0 through 6 rise from Chip and BSP up to Monitoring and remote access on the left, while focal Layer 7 (Security, SBOMs, CRA, and Machinery Regulation) spans vertically across every layer.</desc>
      <defs>
        <pattern id="pl1-dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.85" class="dg-dot"/></pattern>
      </defs>
      <rect width="660" height="344" class="dg-bg"/>
      <rect width="660" height="344" fill="url(#pl1-dots)" opacity="0.55"/>
      <rect x="20" y="24" width="444" height="36" rx="4" class="dg-node"/>
      <text x="36" y="46" class="dg-tag">L6</text><text x="84" y="46" class="dg-name">Monitoring &amp; remote access</text><text x="448" y="46" text-anchor="end" class="dg-sub">Prometheus · MCAP · VPN</text>
      <rect x="20" y="64" width="444" height="36" rx="4" class="dg-node"/>
      <text x="36" y="86" class="dg-tag">L5</text><text x="84" y="86" class="dg-name">Fleet management</text><text x="448" y="86" text-anchor="end" class="dg-sub">cohorts · staged rollouts</text>
      <rect x="20" y="104" width="444" height="36" rx="4" class="dg-node"/>
      <text x="36" y="126" class="dg-tag">L4</text><text x="84" y="126" class="dg-name">Update mechanism on robot</text><text x="448" y="126" text-anchor="end" class="dg-sub">A/B · OSTree · rollback</text>
      <rect x="20" y="144" width="444" height="36" rx="4" class="dg-node"/>
      <text x="36" y="166" class="dg-tag">L3</text><text x="84" y="166" class="dg-name">Application packaging</text><text x="448" y="166" text-anchor="end" class="dg-sub">OCI containers · .deb · snaps</text>
      <rect x="20" y="184" width="444" height="36" rx="4" class="dg-node"/>
      <text x="36" y="206" class="dg-tag">L2</text><text x="84" y="206" class="dg-name">OS image build</text><text x="448" y="206" text-anchor="end" class="dg-sub">Yocto · mkosi · bootc</text>
      <rect x="20" y="224" width="444" height="36" rx="4" class="dg-node"/>
      <text x="36" y="246" class="dg-tag">L1</text><text x="84" y="246" class="dg-name">Operating system</text><text x="448" y="246" text-anchor="end" class="dg-sub">Ubuntu · immutable · custom</text>
      <rect x="20" y="264" width="444" height="36" rx="4" class="dg-node-muted"/>
      <text x="36" y="286" class="dg-tag">L0</text><text x="84" y="286" class="dg-name">Chip &amp; board support (BSP)</text><text x="448" y="286" text-anchor="end" class="dg-sub">Jetson · NXP · Qualcomm · x86</text>
      <rect x="480" y="24" width="160" height="276" rx="6" class="dg-focal"/>
      <text x="560" y="56" text-anchor="middle" class="dg-tag-focal">LAYER 7 · ACROSS ALL</text>
      <text x="560" y="96" text-anchor="middle" class="dg-name-focal">Security &amp; rules</text>
      <text x="560" y="124" text-anchor="middle" class="dg-sub-focal">Secure boot &amp; keys</text>
      <text x="560" y="148" text-anchor="middle" class="dg-sub-focal">Signed OTA &amp; SBOMs</text>
      <text x="560" y="172" text-anchor="middle" class="dg-sub-focal">EU Machinery Reg</text>
      <text x="560" y="196" text-anchor="middle" class="dg-sub-focal">Cyber Resilience Act</text>
      <text x="560" y="220" text-anchor="middle" class="dg-sub-focal">EOL support window</text>
      <line x1="20" y1="312" x2="640" y2="312" class="dg-rule"/>
      <rect x="20" y="322" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="40" y="331" class="dg-legend">Focal: compliance and support span every single layer</text>
      <text x="640" y="331" text-anchor="end" class="dg-callout">Compare vendors by which layers they actually cover.</text>
    </svg>
  </div>
  <figcaption><strong>Why product comparisons talk past each other.</strong> Mender (L4–L5), Foxglove (L6), and Yocto (L1–L2) sit on different floors of the same building.</figcaption>
</figure>

---

## Layer 0: The hardware decides more than you think

The BSP is the part of the stack you can change the least, so start there.

- **NVIDIA Jetson.** JetPack is Ubuntu plus NVIDIA's kernel, bootloader, and GPU software. JetPack 6 uses Ubuntu 22.04 (Orin). JetPack 7 uses Ubuntu 24.04 (Thor, and Orin since 7.2). NVIDIA also supports Canonical's Ubuntu for Jetson, and since JetPack 7.2 it publishes official Yocto recipes (`OE4T`). A/B updates are built in, though you bring the update client and server yourself.
- **NXP, TI, Renesas, Rockchip, and others.** Usually a Yocto-based BSP from the chip vendor, with Debian or Ubuntu images from board makers.
- **Qualcomm Dragonwing.** Qualcomm Linux is Yocto-based, with Ubuntu on some boards. Qualcomm also owns Foundries.io.
- **x86 industrial PCs.** The most freedom. Almost any Linux distribution works.

Check which OS version the BSP locks you to, and for how long. Check that your sensor vendors support it, how firmware updates work, and how long the module will be made. Robots often stay in service long after their first operating system stops getting updates.

---

## Layer 1: The operating system, in four families

### A. Standard Linux (mutable)

**Ubuntu** and **Debian**, updated with `apt`.

- **Good when** you want the fastest path from a laptop to a robot. ROS 2 is Tier 1 on Ubuntu, vendors ship `.deb` packages, and everyone knows the tools. Ubuntu Pro adds up to 10 years of security updates and a real-time kernel.
- **Watch out for** robots drifting apart. With SSH access and writable system files, robots slowly become different, upgrades can stop halfway, and there's no built-in way to undo an OS update. It scales only if nobody changes a robot by hand.

### B. Immutable versions of standard Linux

- **Ubuntu Core:** everything is a snap. An update either finishes completely or is undone automatically.
- **Fedora IoT, RHEL image mode (`bootc`), and RHEL for Edge:** the OS is one versioned image that goes back to the old version if a health check fails (`greenboot`). Red Hat Edge Manager (built on the open-source Flight Control) manages fleets of them.
- **SUSE Linux Micro:** file system snapshots (`btrfs`) make updates safe to undo.
- **Flatcar and Talos:** minimal systems made to run containers or Kubernetes. Strongest on x86 and server-class ARM.
- **NixOS:** the whole system is described in configuration files, and every upgrade can be undone.

- **Good when** you want identical robots without building your own distribution.
- **Watch out for** hardware support on embedded boards. GPU drivers, cameras, and vendor kernels are often missing or only community-supported. Check your exact chip first.

### C. Build your own Linux

- **Yocto / OpenEmbedded:** the industry standard for custom embedded Linux. ROS 2 runs through `meta-ros` (Tier 3), and Jetson through `meta-tegra`. SBOMs and security checks are built in.
- **Buildroot:** simpler and smaller. Best for small devices with one job.
- **Isar, ELBE, debos, and mkosi:** build repeatable system images from normal Debian packages. Ubuntu and Debian teams often overlook them.

- **Good when** you need small images, full control, repeatable builds, and evidence for auditors.
- **Watch out for** what Peridio calls the "Yocto tax": specialist skills, slow builds, and a build system you maintain for the product's whole life.

### D. Ready-made embedded Linux, with updates and a cloud included

- **Wind River Linux** and **eLxr Pro** (Debian-based): paid support and long-term maintenance.
- **Avocado OS (Peridio):** immutable and Yocto-based. Apps run as containers or as add-on system images. Pairs with Avocado Connect.
- **Torizon OS (Toradex):** OSTree updates, container apps, and Uptane security. Best on Toradex modules, production-ready on NXP and TI chips, with community builds for Jetson and x86.
- **Linux microPlatform (Foundries.io, owned by Qualcomm since 2024):** OSTree with TUF security, apps as Docker Compose files, delivered through FoundriesFactory.
- **balenaOS:** made only for containers. Pairs with balenaCloud or the self-hosted openBalena.

- **Good when** you want Yocto-level consistency without hiring a Yocto team.
- **Watch out for** being tied to the vendor's update method, cloud, pricing, and roadmap. Ask what happens if you leave, or if they get bought.

> **On real-time:** `PREEMPT_RT` has been in the standard Linux kernel since version 6.12, and Ubuntu Pro and JetPack 7 ship real-time kernels. Real-time behavior still depends on the whole system (drivers, DDS settings, CPU core isolation), not a box you tick.

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 02 · OS trade-off map</p>
    <p class="diagram-heading">The four operating-system families and what each optimizes for</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 280" role="img" aria-labelledby="pl2-os-families-title pl2-os-families-desc">
      <title id="pl2-os-families-title">Four operating system families for production robots</title>
      <desc id="pl2-os-families-desc">Two-by-two grid comparing A Mutable Debian/Ubuntu, B Immutable standard distros, focal C Build your own Yocto/Isar, and D Ready-made embedded OS platforms with cloud OTA.</desc>
      <defs>
        <pattern id="pl2-dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.85" class="dg-dot"/></pattern>
      </defs>
      <rect width="660" height="280" class="dg-bg"/>
      <rect width="660" height="280" fill="url(#pl2-dots)" opacity="0.55"/>
      <rect x="20" y="20" width="300" height="96" rx="6" class="dg-mask"/>
      <rect x="20" y="20" width="300" height="96" rx="6" class="dg-node"/>
      <text x="36" y="42" class="dg-tag">A · MUTABLE STANDARD LINUX</text>
      <text x="36" y="64" class="dg-name">Ubuntu / Debian (+ Ubuntu Pro)</text>
      <text x="36" y="84" class="dg-sub">+ Fastest ROS 2 Tier 1 bring-up</text>
      <text x="36" y="102" class="dg-sub">− Drifts fast if anyone edits over SSH</text>
      <rect x="340" y="20" width="300" height="96" rx="6" class="dg-mask"/>
      <rect x="340" y="20" width="300" height="96" rx="6" class="dg-node"/>
      <text x="356" y="42" class="dg-tag">B · IMMUTABLE STANDARD LINUX</text>
      <text x="356" y="64" class="dg-name">Ubuntu Core · bootc · SUSE Micro</text>
      <text x="356" y="84" class="dg-sub">+ Atomic updates &amp; clean rollback</text>
      <text x="356" y="102" class="dg-sub">− Verify embedded GPU &amp; sensor BSP first</text>
      <rect x="20" y="132" width="300" height="96" rx="6" class="dg-mask"/>
      <rect x="20" y="132" width="300" height="96" rx="6" class="dg-focal"/>
      <text x="36" y="154" class="dg-tag-focal">C · BUILD YOUR OWN IMAGE</text>
      <text x="36" y="176" class="dg-name-focal">Yocto / Buildroot / Isar / mkosi</text>
      <text x="36" y="196" class="dg-sub-focal">+ Full control, minimal footprint &amp; SBOMs</text>
      <text x="36" y="214" class="dg-sub">− Ongoing build maintenance ("Yocto tax")</text>
      <rect x="340" y="132" width="300" height="96" rx="6" class="dg-mask"/>
      <rect x="340" y="132" width="300" height="96" rx="6" class="dg-node"/>
      <text x="356" y="154" class="dg-tag">D · MANAGED EMBEDDED + CLOUD</text>
      <text x="356" y="176" class="dg-name">Torizon · LmP · Avocado · balena</text>
      <text x="356" y="196" class="dg-sub">+ Yocto rigor without a large OS team</text>
      <text x="356" y="214" class="dg-sub">− Check vendor lock-in &amp; exit path early</text>
      <line x1="20" y1="244" x2="640" y2="244" class="dg-rule"/>
      <rect x="20" y="256" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="40" y="265" class="dg-legend">Focal: custom appliance builds</text>
      <text x="640" y="265" text-anchor="end" class="dg-callout">Choose from hardware + operations constraints, never hype.</text>
    </svg>
  </div>
  <figcaption><strong>Every quadrant works when matched to the team.</strong> A disciplined automated Ubuntu fleet beats an unmaintained custom distro every day.</figcaption>
</figure>

---

## Layers 2 and 3: How your application gets onto the robot

- **Normal packages** (`.deb`, your own `apt` repository): simple, though they drift along with the OS.
- **Containers** (Docker, Podman with Quadlet, and the NVIDIA Container Toolkit for GPUs): the most common choice for ROS teams, because you can update the app without touching the OS. See [Deploying ROS in Production](/writing/ros-production-deployment/) for a full release and rollback example.
- **Snaps:** the standard way on Ubuntu Core.
- **System extensions** (`systemd-sysext`): add-on images on top of a read-only OS. Flatcar and Avocado OS use them.
- **Built into the OS image** (OSTree or `bootc`): one file, one version, one way back.
- **Kubernetes at the edge** (`k3s`, MicroShift, and others): usually too much for one robot, though useful for robots with several onboard computers or for servers on site.

What causes trouble in practice:

- multi-gigabyte images pulled over mobile networks;
- containers that need `--privileged` and host networking for hardware access and ROS 2 discovery;
- GPU libraries in the container that must match the robot's driver and BSP;
- AI models that are bigger than your code and change on a different schedule.

---

## Layer 4: How updates are installed, and undone

- **A/B updates** (RAUC, SWUpdate, the Mender client, NVIDIA's Jetson OTA tools): the safest way to recover, provided you plan the disk layout from day one.
- **OSTree, `rpm-ostree`, and `bootc`:** only changed files are downloaded, and you can boot back into the previous deployment.
- **Snaps:** each snap updates as a whole and reverts automatically if it fails.
- **Package updates** (`apt`, `dnf`): not all-or-nothing. An update that stops halfway can leave the system broken.
- **Container updates:** fast and simple, though they don't touch the kernel, bootloader, BSP, or firmware.
- **TUF and Uptane** (used by Torizon and Foundries.io): protect against a compromised update server, rollback attacks, and tampered files in transit.

These five questions matter more than which tool you pick:

1. **What can you undo?** The app, the OS, the bootloader, the firmware on motor and safety controllers? Undoing an app update is not the same as going back to the old OS.
2. **What happens if the power cuts out mid-update**, far from any technician?
3. **Who decides when to update?** Your cloud, a fleet manager, or the person standing next to a robot mid-shift?
4. **How many computers are in one robot**, and must they update together?
5. **How much bandwidth do you have?** Do you need delta updates, resumable downloads, or offline USB/local-server updates?

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 03 · Atomic OS recovery</p>
    <p class="diagram-heading">How A/B root partitions survive a power cut mid-update</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 256" role="img" aria-labelledby="pl3-ab-update-title pl3-ab-update-desc">
      <title id="pl3-ab-update-title">A/B partition update and automatic bootloader fallback</title>
      <desc id="pl3-ab-update-desc">While Slot A runs active OS v1 untouched, the updater streams v2 into inactive Slot B; on reboot, a focal boot health check confirms v2 works or falls back automatically to Slot A.</desc>
      <defs>
        <pattern id="pl3-dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.85" class="dg-dot"/></pattern>
        <marker id="pl3-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" class="dg-arrow"/></marker>
        <marker id="pl3-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" class="dg-arrow-accent"/></marker>
      </defs>
      <rect width="660" height="256" class="dg-bg"/>
      <rect width="660" height="256" fill="url(#pl3-dots)" opacity="0.55"/>
      <path d="M 156,92 H 196 Q 204,92 204,84 V 68 Q 204,60 212,60 H 236" class="dg-line" marker-end="url(#pl3-arrow)"/>
      <path d="M 156,128 H 196 Q 204,128 204,136 V 156 Q 204,164 212,164 H 236" class="dg-line-accent" marker-end="url(#pl3-arrow-accent)"/>
      <line x1="428" y1="164" x2="476" y2="164" class="dg-line-accent" marker-end="url(#pl3-arrow-accent)"/>
      <path d="M 558,136 V 68 Q 558,60 550,60 H 428" class="dg-line-dashed" marker-end="url(#pl3-arrow)"/>
      <rect x="444" y="90" width="104" height="14" rx="2" class="dg-mask"/>
      <text x="496" y="100" text-anchor="middle" class="dg-edge">FAIL → FALLBACK</text>
      <rect x="20" y="80" width="136" height="64" rx="6" class="dg-mask"/>
      <rect x="20" y="80" width="136" height="64" rx="6" class="dg-node"/>
      <text x="88" y="106" text-anchor="middle" class="dg-name">Bootloader</text>
      <text x="88" y="124" text-anchor="middle" class="dg-sub">boot count &amp; slot</text>
      <rect x="236" y="32" width="192" height="56" rx="6" class="dg-mask"/>
      <rect x="236" y="32" width="192" height="56" rx="6" class="dg-node"/>
      <text x="332" y="56" text-anchor="middle" class="dg-name">Slot A · OS v1 (known good)</text>
      <text x="332" y="74" text-anchor="middle" class="dg-sub">untouched during download</text>
      <rect x="236" y="136" width="192" height="56" rx="6" class="dg-mask"/>
      <rect x="236" y="136" width="192" height="56" rx="6" class="dg-focal"/>
      <text x="332" y="160" text-anchor="middle" class="dg-name-focal">Slot B · OS v2 (trial boot)</text>
      <text x="332" y="178" text-anchor="middle" class="dg-sub-focal">written in background</text>
      <rect x="476" y="136" width="164" height="56" rx="6" class="dg-mask"/>
      <rect x="476" y="136" width="164" height="56" rx="6" class="dg-focal"/>
      <text x="558" y="160" text-anchor="middle" class="dg-name-focal">Health check</text>
      <text x="558" y="178" text-anchor="middle" class="dg-sub-focal">marks Slot B good</text>
      <line x1="20" y1="214" x2="640" y2="214" class="dg-rule"/>
      <rect x="20" y="226" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="40" y="235" class="dg-legend">Focal: trial boot &amp; commit gate</text>
      <text x="640" y="235" text-anchor="end" class="dg-callout">Plan disk partitions before robot #1 ships.</text>
    </svg>
  </div>
  <figcaption><strong>No half-upgraded robots.</strong> If power dies while writing Slot B—or if OS v2 fails to come online—Slot A is still intact and ready to boot.</figcaption>
</figure>

---

## Layer 5: Fleet management

This is the server side. It tracks every robot, decides which cohort gets which release, rolls updates out step by step, and keeps an audit trail.

- **Self-hosted and open source:** Mender (some features like delta updates and audit logs are paid), Eclipse hawkBit (pairs with SWUpdate or RAUC; you bring the UI), Flight Control (Git-driven, for `bootc` and OSTree devices), and openBalena.
- **Commercial, usually paired with their own OS:** balenaCloud, Torizon Cloud (also available on-premises), FoundriesFactory, Avocado Connect, Red Hat Edge Manager, Canonical Landscape, Wind River, and Memfault (monitoring plus OTA, part of Nordic Semiconductor since 2025).
- **Big clouds:** AWS IoT and Azure Device Update. Convenient if you already live on that cloud, though your devices and telemetry get tied to it.
- **Made for robots:** Robotair *(disclosure: I'm a founder)* deploys Docker Compose apps on an existing Ubuntu or Debian install, with CI pipelines for ROS, fleets, rollback, and monitoring. Formant, InOrbit (which open-sourced OpenRobOps in 2026), Foxglove, and Open-RMF cover robot operations and data rather than OS updates.

> **Plan for vendors to change.** AWS shut down RoboMaker in 2025. Google shut down Cloud IoT Core in 2023. Chip companies bought Foundries.io and Memfault. Know how you would leave before you sign up.

---

## Layer 6: Monitoring and remote access

The short version:

- **metrics and logs:** Prometheus, Grafana, Loki, and OpenTelemetry;
- **robot data:** `rosbag2`, MCAP, and Foxglove;
- **fleet health:** Memfault, Formant, or InOrbit;
- **remote access:** WireGuard or Tailscale.

Whatever you pick, a field engineer must be able to answer: *"What exact software is running on this robot right now?"* For safety-related software, the Machinery Regulation expects that answer at any time.

---

## Layer 7: Security, rules, and long-term support

**On the robot:** secure boot, disk encryption, signed updates, locked-down SSH and user accounts, and a hardening baseline such as the CIS benchmarks.

**In your releases:** an SBOM for every release (tools like Syft or Yocto generate one), vulnerability scanning (Trivy, Grype), and a real triage process to decide which findings actually affect your robot.

**Rules and standards** that often apply *(not legal advice)*: the CRA and the Machinery Regulation, IEC 62443 for industrial security, ISO 10218 and ISO 3691-4 for robot and AMR safety, EN 18031 for connected radio products, and UNECE R155/R156 for road vehicles. Note that a substantial software modification to a machine can legally make you its manufacturer.

Two lessons that hold everywhere:

- No update tool makes your robot compliant on its own. Compliance is judged on your whole system and your engineering process.
- The support period you promise customers must fit inside the support periods of everything underneath you.

---

## All the options in one table

Checked against vendor documentation in November–December 2026 (verify current hardware and pricing before committing):

| Option | Layers | Apps & update model | Hardware fit | Watch out for |
| --- | --- | --- | --- | --- |
| **Ubuntu / Debian (+ Ubuntu Pro)** | 1 | `.deb`, containers, snaps; `apt` (not atomic) | Widest support | ROS 2 Tier 1 on Ubuntu; drifts without strict automation |
| **NVIDIA Jetson Linux (JetPack)** | 0–1, 4 | `.deb`, containers; built-in A/B OTA tools | Jetson only | BSP locks Ubuntu version; build your own update server |
| **Ubuntu Core** | 1–5 | Snaps with automatic rollback; Snap Store / Landscape | Certified boards | Team must package everything as snaps |
| **Fedora IoT / RHEL image mode + Edge Manager** | 1–5 | Podman / MicroShift; `rpm-ostree` / `bootc` + `greenboot` | x86, ARM | Embedded board and GPU support varies by chip |
| **SUSE Linux Micro** | 1, 4 | Podman, `k3s`; `btrfs` snapshot rollback | x86, ARM | Built more for edge servers/gateways than robots |
| **Flatcar / Talos** | 1, 4 | Containers / K8s; A/B OS image updates | x86, server ARM | Thin embedded board and sensor driver support |
| **NixOS** | 1–4 | Declarative Nix config + rollback | x86, RPi; patchy elsewhere | Steep learning curve; large closures |
| **Yocto / OpenEmbedded** | 1–2 | Custom image (`meta-ros`, `meta-tegra`) + RAUC/SWUpdate/OSTree | Widest embedded | Full control, plus the ongoing "Yocto tax"; ROS 2 is Tier 3 |
| **Buildroot** | 1–2 | Minimal image + RAUC or SWUpdate | Wide embedded | Best for small single-purpose devices, not heavy ROS stacks |
| **Isar / ELBE / debos / mkosi** | 1–2 | Repeatable images built from Debian packages | Anywhere Debian runs | You own image build maintenance and updater integration |
| **Wind River Linux / eLxr Pro** | 1–5 | Commercial Yocto or Debian with long-term paid support | Wide | Commercial vendor cost and dependency |
| **Avocado OS + Connect (Peridio)** | 1–6 | Yocto immutable OS + containers / sysext + A/B | NVIDIA, NXP, Qualcomm, others | Tied to Peridio's platform |
| **Torizon OS + Cloud (Toradex)** | 1–6 | Yocto + OSTree + containers, Uptane security | Toradex, NXP, TI; community Jetson/x86 | Support level varies by board |
| **Linux microPlatform + FoundriesFactory** | 1–5 | Yocto + OSTree + Compose apps, TUF security | Wide | Owned by Qualcomm since 2024 |
| **balenaOS + balenaCloud / openBalena** | 1–6 | Yocto container OS with delta pulls | Wide, including Jetson | Containers required; openBalena has fewer features |
| **Mender** | 4–5 | A/B OS and app update modules; open-source or hosted | Any Linux | Delta updates and audit features require paid tiers |
| **RAUC / SWUpdate + Eclipse hawkBit** | 4–5 | A/B image updaters paired with self-hosted rollout server | Wide | You build the UI and glue; hawkBit is a Java backend |
| **Memfault (Nordic)** | 5–6 | Cloud Linux OTA + crash/health observability | Wide | Owned by Nordic Semiconductor since 2025 |
| **AWS IoT / Azure Device Update** | 4–6 | Cloud jobs, package and image rollouts | Wide | Ties fleet operations and data to that cloud |
| **Robotair** *(founder disclosure)* | 3, 5–6 | Docker Compose on Ubuntu/Debian; ROS CI, rollout, rollback | Jetson, x86, ARM | Covers the app/fleet layer; OS and BSP updates stay separate |
| **Formant / InOrbit (OpenRobOps) / Foxglove** | 6 | Telemetry, robot ops, visualization (not OS updaters) | Any | Pair alongside Layers 1–5 rather than replacing them |

---

## Why I won't recommend a stack

Every option above is the right answer for someone.

I've seen a standard Linux setup with strict automation keep more than a thousand robots running. And an immutable OS that can't run your cameras will stall a project, however clean it looks on slides. The difference is never the OS. It's whether the choice came from the requirements.

So here's my rule:

> **I never recommend any stack in this post until I clearly understand the requirements, the scope, and the problem. You shouldn't either. And don't accept a recommendation from anyone who hasn't done that work first.**

Before anyone names a product, ask:

- **The problem:** What is actually failing, or about to? Write it in one paragraph.
- **Business:** How many robots now, and in three years? Who runs them, you or your customer? What support period will you promise? Is paying per device cheaper than maintaining your own tooling?
- **Operations:** Who may start an update, and when? What must be undoable? How reliable is site connectivity?
- **Hardware:** Which BSP, and which OS version does it lock you to? What do your sensor vendors support? How many computers sit inside one robot?
- **Software:** Is your ROS version Tier 1 on this OS? Do you need real-time? How big are your AI models?
- **Security:** Which rules apply? What will customer IT allow? What audit evidence must you produce?
- **Team:** Who maintains this in year five? Who gets the call when an update fails?

Then write one problem statement. For example: *"We need to send weekly updates to 1,500 warehouse robots across four hardware versions. We run them ourselves, on site Wi-Fi we don't control, and we must produce the evidence the CRA requires."* That one sentence rules out half the options, and a different half for every team.

The same robot can have three right answers depending on how it is operated:

- **You run the fleet, and the network is reliable:** step-by-step rollouts from the cloud fit, and so do most fleet platforms.
- **Your customer owns the robot, and it may be mid-job:** the customer decides when to update. Tools that push updates automatically either drop out or need a local approval gate.
- **There's no internet connection:** you need self-hosting, offline update bundles, and local mirrors. Cloud-only platforms drop out immediately.

How I make the decision:

1. List each requirement and where it comes from. Mark the non-negotiables.
2. Scan the options above, including building in-house.
3. Test the top two or three on real hardware over a throttled network. **Cut the power mid-update.**
4. Record the choice, the rejected alternatives, and your exit plan in a one-page Architecture Decision Record (ADR).
5. Set a date to review it.

---

## What I've learned from building and running these stacks

I've sat on most sides of this decision: building ROS 2 factory systems at Fraunhofer IPA, founding Robotair, and leading DevOps and infrastructure for more than 1,500 production robots at an industrial robotics company. Four lessons stuck.

**A standard OS can scale, if nobody changes robots by hand.** On the 1,500-robot fleet, the robots stayed consistent without an exotic OS. What did the work was setup as code (Ansible for robots, Terraform for servers), a hybrid of on-prem servers and cloud, and deployment metrics we actually watched. The first "quick fix over SSH" is where drift begins. (More in [Scaling Robot Fleets](/writing/scaling-robot-fleets/).)

**Containers must match the hardware.** On Jetson, the GPU and multimedia libraries in your container must match the robot's JetPack line. Start from NVIDIA's matching images rather than generic ARM64 Ubuntu. Full details in [Docker on NVIDIA Jetson Orin: What Is NVIDIA L4T Base?](/writing/jetson-orin-docker-base-image/).

**Pick a stack the people running it can own.** At Fraunhofer IPA, our systems were handed over to industry partners. A clever stack that only its author understands is an operational risk.

**Most teams aren't stuck on the OS.** While building Robotair, I met very few teams blocked by their Linux distribution. Almost all of them were stuck on everything around it: getting cleanly from Git to a robot, rolling out in rings, undoing a bad release fast, and knowing what's running on robot number 417.

---

## Closing

There's no single best Linux stack for robots. There are stacks whose trade-offs you chose on purpose, and stacks whose trade-offs you discovered in the field. I hope this map helps you build the first kind.

Making this decision right now, or spot a vendor detail that changed? I'm always happy to compare notes on [LinkedIn](https://www.linkedin.com/in/ragesh-ramachandran/).

---

### Sources

- Earlier Medium edition: [The Production Linux Stack for Robotics and Physical AI](https://rragesh.medium.com/the-production-linux-stack-for-robotics-and-physical-ai-74f5457dd438)
- [ROS 2 releases and end-of-life dates](https://docs.ros.org/en/jazzy/Releases.html) · [Ubuntu release lifecycle](https://ubuntu.com/project/docs/release-team/list-of-releases/)
- [NVIDIA JetPack Archive and Jetson Linux 39.2.2 notes](https://developer.nvidia.com/embedded/jetpack-archive)
- [EU Cyber Resilience Act: reporting obligations](https://digital-strategy.ec.europa.eu/en/policies/cra-reporting) · [EU Machinery Regulation 2023/1230](https://single-market-economy.ec.europa.eu/sectors/mechanical-engineering/machinery_en)
