---
title: 'Robotics DevOps Engineer: Skills, Responsibilities, and Career FAQ'
seoTitle: 'Robotics DevOps Engineer: Skills & Responsibilities FAQ'
description: What does a Robotics DevOps Engineer do? A field FAQ on skills, ROS 2, Linux, OTA updates, career paths, and hiring, from running 1,500+ production robots.
summary: Twelve practical answers on skills, ROS 2, Linux, OTA updates, career paths, and hiring.
group: role-and-career
author: Ragesh Ramachandran
order: 8
faq:
- question: What is a Robotics DevOps Engineer?
  answer: 'A Robotics DevOps Engineer builds and runs the systems that move robot software from Git onto real hardware safely and repeatably: automated builds, simulation and bench tests, versioned packaging, staged over-the-air (OTA) updates, fleet monitoring, and fast rollback when an update goes wrong.'
- question: How is a Robotics DevOps Engineer different from a Cloud DevOps Engineer?
  answer: Cloud DevOps assumes uniform virtual servers, reliable data-center networks, and disposable instances. Robotics DevOps deals with physical machines that move around people, lose Wi-Fi mid-shift, lock user-space libraries to kernel and GPU firmware, and cannot simply be deleted and recreated when an update fails.
- question: What are the main responsibilities of a Robotics DevOps Engineer?
  answer: 'Day-to-day work covers six areas: reproducible CI builds, automated simulation and hardware-in-the-loop testing, packaging and staged OTA rollouts, fleet monitoring and secure remote access, debugging hardware-software mismatches in the field, and keeping release and security records.'
- question: What skills do you need to become a Robotics DevOps Engineer?
  answer: Start with strong Linux, systemd, and networking fundamentals, followed by Git, Bash, and Python, Docker or Podman on embedded Linux, ROS 2 communication and testing, infrastructure-as-code tools like Ansible and Terraform, and fleet observability with Prometheus, Grafana, Loki, and rosbag2/MCAP.
- question: Which programming languages should a Robotics DevOps Engineer learn?
  answer: Python and Bash do most of the daily automation, testing, and deployment glue. You also need enough C++ and CMake/colcon fluency to diagnose build, linker, and runtime crashes in ROS 2 packages without guessing, plus YAML and HCL for CI pipelines, Ansible, and Terraform.
- question: Do you need ROS 2, Kubernetes, or Yocto to work in Robotics DevOps?
  answer: ROS 2 is essential at most modern AMR, industrial, and Physical AI startups, though non-ROS stacks still rely on the same Linux and release fundamentals. Kubernetes is rarely needed on single-computer robots where Docker Compose and Ansible fit better; Yocto matters mainly when building custom embedded Linux appliances.
- question: How do you transition into Robotics DevOps from Cloud DevOps, Robotics Software, or Embedded Engineering?
  answer: If you come from Cloud DevOps, put ROS 2 on real Linux edge hardware and learn device passthrough, DDS networking, and offline recovery. If you come from Robotics Software, containerize your stack and automate CI and rollback. If you come from Embedded, build automated CI, fleet inventory, and staged OTA rollouts on top of your board knowledge.
- question: Can a Robotics DevOps Engineer work remotely?
  answer: Usually hybrid. CI pipelines, cloud infrastructure, Terraform, and fleet dashboards work fine from anywhere, while sensor bring-up, hardware-in-the-loop test benches, and power-cut update drills require either regular lab days or a well-instrumented remote hardware bench.
- question: When should a robotics startup hire its first Robotics DevOps Engineer?
  answer: 'Hire when software delivery starts slowing down product or customer growth: usually as pilots move past the first handful of robots into multiple customer sites, when releases depend on one engineer SSHing into machines by hand, or when core robotics engineers spend half their week on deployment and field firefighting.'
---

A **Robotics DevOps Engineer** (sometimes called a **RobotOps** or **Robotics Release & Infrastructure Engineer**) builds the bridge between robot code in Git and physical robots working at customer sites.

I've spent the past decade living in this exact role: building autonomous rovers, deploying ROS 2 factory fleets at Fraunhofer IPA, founding [Robotair](https://robotair.io/), leading Robotics DevOps and infrastructure for **more than 1,500 production robots** at NODE Robotics (over 100,000 software deliveries), and building the software factory for defense robotics today.

Every week, engineers and founders message me with the same questions: *What does the role actually own? How is it different from normal DevOps? What should I learn first? When should we hire one?*

Here is my field guide, organized as a straight-talking FAQ.

**Jump to a question:**
- [What is a Robotics DevOps Engineer?](#what-is-a-robotics-devops-engineer)
- [How is Robotics DevOps different from Cloud DevOps?](#how-is-a-robotics-devops-engineer-different-from-a-cloud-devops-engineer)
- [What are the day-to-day responsibilities?](#what-are-the-main-responsibilities-of-a-robotics-devops-engineer)
- [What skills do you actually need (and in what order)?](#what-skills-do-you-need-to-become-a-robotics-devops-engineer)
- [Which programming languages matter most?](#which-programming-languages-should-a-robotics-devops-engineer-learn)
- [Do you need ROS 2, Kubernetes, or Yocto?](#do-you-need-ros-2-kubernetes-or-yocto-to-work-in-robotics-devops)
- [What does a real Robotics DevOps incident look like?](#what-does-a-real-robotics-devops-incident-look-like)
- [How do you break into the role from Cloud, Robotics, or Embedded?](#how-do-you-transition-into-robotics-devops-from-cloud-devops-robotics-software-or-embedded-engineering)
- [What portfolio project actually gets interviews?](#what-portfolio-project-proves-you-can-do-the-job)
- [Can a Robotics DevOps Engineer work remotely?](#can-a-robotics-devops-engineer-work-remotely)
- [Is Robotics DevOps a good long-term career?](#is-robotics-devops-a-good-long-term-career)
- [When should a startup hire one, and what should you ask in interviews?](#when-should-a-robotics-startup-hire-its-first-robotics-devops-engineer)

---

## What is a Robotics DevOps Engineer?

A Robotics DevOps Engineer builds and runs the systems that move robot software from Git onto real hardware safely and repeatably: automated builds, simulation and bench tests, versioned packaging, staged over-the-air (OTA) updates, fleet monitoring, and fast rollback when an update goes wrong.

You sit right between three groups who often speak different languages:

- **Robotics software engineers** writing perception, localization, planning, and control;
- **Hardware and embedded engineers** owning compute modules, cameras, LiDARs, CAN buses, and firmware;
- **Field and operations teams** keeping robots running on customer floors.

Your job is not to write the SLAM algorithm or design the PCB. Your job is to make sure that when a robot stops behaving after a release, the team can answer three questions in under two minutes: **What exact version is running? What changed? How do we get this robot back to work safely?**

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 01 · Organizational bridge</p>
    <p class="diagram-heading">Robotics DevOps connects three teams that speak different languages</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 256" role="img" aria-labelledby="rd1-bridge-role-title rd1-bridge-role-desc">
      <title id="rd1-bridge-role-title">Robotics DevOps bridging autonomy software, embedded hardware, and field operations</title>
      <desc id="rd1-bridge-role-desc">Robotics Software, Hardware and Embedded, and Field Operations connect through focal Robotics DevOps, which owns CI builds, HIL verification, staged OTA rollouts, and two-minute rollback clarity.</desc>
      <defs>
        <pattern id="rd1-dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.85" class="dg-dot"/></pattern>
        <marker id="rd1-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" class="dg-arrow-accent"/></marker>
      </defs>
      <rect width="660" height="256" class="dg-bg"/>
      <rect width="660" height="256" fill="url(#rd1-dots)" opacity="0.55"/>
      <path d="M 110,84 V 104 Q 110,112 118,112 H 212 Q 220,112 220,120 V 136" class="dg-line-accent" marker-end="url(#rd1-arrow-accent)"/>
      <line x1="330" y1="84" x2="330" y2="136" class="dg-line-accent" marker-end="url(#rd1-arrow-accent)"/>
      <path d="M 550,84 V 104 Q 550,112 542,112 H 448 Q 440,112 440,120 V 136" class="dg-line-accent" marker-end="url(#rd1-arrow-accent)"/>
      <rect x="20" y="28" width="180" height="56" rx="6" class="dg-mask"/>
      <rect x="20" y="28" width="180" height="56" rx="6" class="dg-node"/>
      <text x="110" y="52" text-anchor="middle" class="dg-name">Robotics Software</text>
      <text x="110" y="70" text-anchor="middle" class="dg-sub">SLAM, Nav2 &amp; control</text>
      <rect x="240" y="28" width="180" height="56" rx="6" class="dg-mask"/>
      <rect x="240" y="28" width="180" height="56" rx="6" class="dg-node"/>
      <text x="330" y="52" text-anchor="middle" class="dg-name">Hardware &amp; Embedded</text>
      <text x="330" y="70" text-anchor="middle" class="dg-sub">SOMs, sensors &amp; CAN</text>
      <rect x="460" y="28" width="180" height="56" rx="6" class="dg-mask"/>
      <rect x="460" y="28" width="180" height="56" rx="6" class="dg-node"/>
      <text x="550" y="52" text-anchor="middle" class="dg-name">Field Operations</text>
      <text x="550" y="70" text-anchor="middle" class="dg-sub">customer floors &amp; SLAs</text>
      <rect x="136" y="136" width="388" height="64" rx="6" class="dg-mask"/>
      <rect x="136" y="136" width="388" height="64" rx="6" class="dg-focal"/>
      <text x="330" y="162" text-anchor="middle" class="dg-name-focal">Robotics DevOps / Release Infrastructure</text>
      <text x="330" y="182" text-anchor="middle" class="dg-sub-focal">CI + HIL benches · digest OTA · fleet telemetry · fast rollback</text>
      <line x1="20" y1="216" x2="640" y2="216" class="dg-rule"/>
      <rect x="20" y="228" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="40" y="237" class="dg-legend">Focal: turns lab code into dependable field releases</text>
      <text x="640" y="237" text-anchor="end" class="dg-callout">Version + diff + rollback in under two minutes.</text>
    </svg>
  </div>
  <figcaption><strong>One shared release contract.</strong> Instead of three teams guessing across Slack during an outage, everyone looks at the same versioned artifact, hardware revision, and health signal.</figcaption>
</figure>

---

## How is a Robotics DevOps Engineer different from a Cloud DevOps Engineer?

Cloud DevOps assumes uniform virtual servers, reliable data-center networks, and disposable instances. Robotics DevOps deals with physical machines that move around people, lose Wi-Fi mid-shift, lock user-space libraries to kernel and GPU firmware, and cannot simply be deleted and recreated when an update fails.

If you come from AWS or Kubernetes, here is what changes on day one:

| Dimension | Cloud / Web DevOps | Robotics DevOps |
| --- | --- | --- |
| **Target machine** | Elastic cloud VMs (`x86_64` / Graviton) you can destroy and recreate in seconds | Heterogeneous onboard PCs and ARM SOMs (Jetson Orin, RPi, industrial x86) bolted inside moving machines |
| **Hardware coupling** | Kernel and hardware are abstracted away | Containers still depend on exact host kernels, `/dev` buses, udev rules, and JetPack / BSP drivers |
| **Network reality** | Multi-gigabit data center links | Patchy warehouse Wi-Fi, 4G/5G dead zones, strict customer firewalls, and offline factories |
| **When you can deploy** | Anytime behind a load balancer | Only when the robot is idle/docked, inside an approved customer window, never mid-pick or mid-crossing |
| **What "healthy" means** | HTTP `200 OK` and low latency | Nodes up, sensors streaming at expected Hz/QoS, transforms valid, watchdogs clear, battery/thermals nominal |
| **Cost of a bad update** | Pager alert and instant traffic shift | A 200 kg robot stuck in a customer aisle 800 km away, needing a van roll if recovery fails |

---

## What are the main responsibilities of a Robotics DevOps Engineer?

Day-to-day work covers six areas: reproducible CI builds, automated simulation and hardware-in-the-loop testing, packaging and staged OTA rollouts, fleet monitoring and secure remote access, debugging hardware-software mismatches in the field, and keeping release and security records.

In practice, that breaks down like this:

1. **Build and CI pipelines:** turning messy developer workspaces into clean, deterministic `colcon` / CMake / Docker / Pixi builds on GitHub Actions, GitLab CI, or self-hosted GPU runners.
2. **Simulation and hardware-in-the-loop (HIL) benches:** running automated launch tests, `rosbag2` / MCAP data replays, Gazebo or Isaac Sim checks, and physical bench rigs with real sensors before code ever reaches a customer site.
3. **Packaging and safe OTA delivery:** shipping digest-pinned containers, `.deb` packages, or A/B OS images across staging, canary, and production rings, with pre-staged rollback when a health check fails. (See [Deploying ROS in Production](/writing/ros-production-deployment/).)
4. **Fleet observability and remote access:** setting up Prometheus, Grafana, Loki, MCAP bag uploads, and outbound VPNs (WireGuard, Tailscale) so engineers see CPU, disk, sensor rates, and versions without asking customer IT to open ports.
5. **Hardware-software field triage:** figuring out why a release that passed in simulation fails only on Revision B carrier boards or on one factory's multicast-blocked Wi-Fi.
6. **Security, quality, and compliance evidence:** generating SBOMs, signing releases, managing per-robot credentials, and building the traceability required by standards like ISO 9001, CE marking, the EU Machinery Regulation, and the Cyber Resilience Act.

---

## What skills do you need to become a Robotics DevOps Engineer?

Start with strong Linux, systemd, and networking fundamentals, followed by Git, Bash, and Python, Docker or Podman on embedded Linux, ROS 2 communication and testing, infrastructure-as-code tools like Ansible and Terraform, and fleet observability with Prometheus, Grafana, Loki, and rosbag2/MCAP.

If I were learning the job from scratch today, I would learn them in this exact order, because each layer sits on top of the previous one:

1. **Linux internals and networking (non-negotiable):** `systemd` services and timers, `journalctl`, udev rules, serial/CAN/USB permissions (`/dev/ttyUSB*`, `video` group), SSH keys, subnets, multicast, routing, and firewalls. When a robot won't come online, 70% of the job is calm Linux and network debugging.
2. **Git, reproducible environments, and build systems:** clean branching, Conventional Commits, `colcon`, CMake basics, `rosdep`, and package lockfiles (`pixi.lock`, `requirements.txt`, `.repos`).
3. **Containers on edge and GPU hardware:** multi-stage Dockerfiles, Podman rootless/Quadlet workflows, `--device` passthrough, and matching container images to board support packages like NVIDIA JetPack / L4T on Jetson Orin ([full guide here](/writing/jetson-orin-docker-base-image/)).
4. **ROS 2 mechanics (beyond "hello world"):** nodes, topics, services, actions, parameters, launch files, namespaces, `ROS_DOMAIN_ID`, DDS discovery quirks, Quality of Service (QoS) compatibility, and `launch_testing`.
5. **Provisioning and infrastructure as code:** **Ansible** for configuring robots from a blank disk without human drift, and **Terraform** for repeatable cloud/on-prem servers. On the 1,500+ robot fleet I led, Ansible + Terraform did far more daily heavy lifting than any trendy orchestrator.
6. **Monitoring, robot data, and delivery metrics:** Prometheus + Grafana + Loki for system/fleet health, `rosbag2` / MCAP + Foxglove for robot-level debugging, and tracking [DORA metrics](https://dora.dev/) across releases.

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 02 · Learning roadmap</p>
    <p class="diagram-heading">Build the skill stack from Linux internals up—never top-down</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 328" role="img" aria-labelledby="rd2-skill-stack-title rd2-skill-stack-desc">
      <title id="rd2-skill-stack-title">Six-layer Robotics DevOps skill progression from Linux internals to fleet observability</title>
      <desc id="rd2-skill-stack-desc">Six stacked skill layers starting at focal foundation L1 Linux internals and networking, followed by L2 Git and colcon, L3 Edge/GPU containers, L4 ROS 2 and DDS QoS, L5 Ansible and Terraform, and L6 Fleet observability.</desc>
      <defs>
        <pattern id="rd2-dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.85" class="dg-dot"/></pattern>
      </defs>
      <rect width="660" height="328" class="dg-bg"/>
      <rect width="660" height="328" fill="url(#rd2-dots)" opacity="0.55"/>
      <text x="48" y="32" text-anchor="middle" class="dg-tag">FLEET</text>
      <line x1="48" y1="44" x2="48" y2="256" class="dg-line"/>
      <polygon points="44,48 52,48 48,40" class="dg-arrow"/>
      <text x="48" y="274" text-anchor="middle" class="dg-tag">METAL</text>
      <rect x="96" y="28" width="544" height="38" rx="4" class="dg-node"/>
      <text x="112" y="51" class="dg-tag">06</text><text x="152" y="51" class="dg-name">Observability &amp; DORA</text><text x="624" y="51" text-anchor="end" class="dg-sub">Prometheus · Grafana · MCAP · Foxglove</text>
      <rect x="96" y="70" width="544" height="38" rx="4" class="dg-node"/>
      <text x="112" y="93" class="dg-tag">05</text><text x="152" y="93" class="dg-name">Provisioning as code</text><text x="624" y="93" text-anchor="end" class="dg-sub">Ansible for robots · Terraform for cloud</text>
      <rect x="96" y="112" width="544" height="38" rx="4" class="dg-node"/>
      <text x="112" y="135" class="dg-tag">04</text><text x="152" y="135" class="dg-name">ROS 2 mechanics</text><text x="624" y="135" text-anchor="end" class="dg-sub">DDS discovery · QoS · launch_testing</text>
      <rect x="96" y="154" width="544" height="38" rx="4" class="dg-node"/>
      <text x="112" y="177" class="dg-tag">03</text><text x="152" y="177" class="dg-name">Edge &amp; GPU containers</text><text x="624" y="177" text-anchor="end" class="dg-sub">Docker / Podman · --device · L4T</text>
      <rect x="96" y="196" width="544" height="38" rx="4" class="dg-node"/>
      <text x="112" y="219" class="dg-tag">02</text><text x="152" y="219" class="dg-name">Git &amp; deterministic builds</text><text x="624" y="219" text-anchor="end" class="dg-sub">colcon · CMake · rosdep · lockfiles</text>
      <rect x="96" y="238" width="544" height="38" rx="4" class="dg-focal"/>
      <text x="112" y="261" class="dg-tag-focal">01</text><text x="152" y="261" class="dg-name-focal">Linux &amp; networking</text><text x="624" y="261" text-anchor="end" class="dg-sub-focal">systemd · udev · /dev · subnets · routing</text>
      <line x1="20" y1="292" x2="640" y2="292" class="dg-rule"/>
      <rect x="20" y="304" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="40" y="313" class="dg-legend">Focal: 70% of real field debugging lives in Layer 01</text>
      <text x="640" y="313" text-anchor="end" class="dg-callout">Each upper skill rests on the one below it.</text>
    </svg>
  </div>
  <figcaption><strong>Don't skip Layer 01.</strong> Orchestrators and dashboards won't save you when a udev permission or multicast route blocks a sensor on site.</figcaption>
</figure>

---

## Which programming languages should a Robotics DevOps Engineer learn?

Python and Bash do most of the daily automation, testing, and deployment glue. You also need enough C++ and CMake/colcon fluency to diagnose build, linker, and runtime crashes in ROS 2 packages without guessing, plus YAML and HCL for CI pipelines, Ansible, and Terraform.

- **Python:** your primary language for launch files, integration tests, build scripts, fleet APIs, bag inspection, and ROS 2 utility nodes.
- **Bash / POSIX shell:** entrypoints, provisioning hooks, health checks, and quick diagnostics on stripped-down robot containers.
- **Reading C++ (and CMake):** you rarely write motion-planning math, yet you *will* fix broken `CMakeLists.txt` exports, missing `.so` shared libraries, ABI mismatches, and segfault backtraces in CI.
- **Go or Rust (nice bonus, not first):** handy later if you write lightweight on-robot OTA/telemetry daemons or work with modern cloud-native tooling.

---

## Do you need ROS 2, Kubernetes, or Yocto to work in Robotics DevOps?

ROS 2 is essential at most modern AMR, industrial, and Physical AI startups, though non-ROS stacks still rely on the same Linux and release fundamentals. Kubernetes is rarely needed on single-computer robots where Docker Compose and Ansible fit better; Yocto matters mainly when building custom embedded Linux appliances.

Let's be honest about all three, because job descriptions often throw every buzzword into one bullet list:

- **ROS 2:** learn it. Even companies with custom C++ or Rust middleware use the exact same pub/sub, sensor-rate, recording, and hardware-in-the-loop concepts. ROS 1 reached end of life in 2025; focus on **ROS 2 Jazzy or Humble**.
- **Kubernetes (`k8s` / `k3s`):** useful on cloud backends (simulation farms, fleet servers) and occasionally on multi-computer robots. On a single onboard robot computer, Kubernetes is almost always overkill. Docker Compose or Podman + systemd is simpler to debug at 2 am over weak Wi-Fi.
- **Yocto / OpenEmbedded:** worth knowing how it fits into [the production Linux stack](/writing/production-linux-stack-robotics/), especially for custom ARM boards or strict A/B OS images (`RAUC`, `OSTree`). Don't let not knowing Yocto stop you from applying to roles that run Ubuntu or JetPack.

---

## What does a real Robotics DevOps incident look like?

Picture a Tuesday rollout. You promote release `2.4.0` to three canary AMRs in a warehouse. Your fleet dashboard shows all three containers `Up`. `ros2 topic list` shows `/camera/depth/points`. Yet none of the three canary robots will start a mission, while the rest of the site on `2.3.2` runs fine.

Here is what a strong Robotics DevOps Engineer does, in order:

1. **Stop the bleeding first.** Pause promotion so `2.4.0` doesn't hit the other forty robots, and grab logs + active `release.env` from a canary unit *before* anyone restarts containers and wipes the state.
2. **Compare against a known-good unit at the interface boundary.** Run `ros2 topic info -v /camera/depth/points` and check message rate (`ros2 topic hz`). You spot it immediately: a config cleanup changed the camera publisher to `BEST_EFFORT` while the obstacle layer still requests `RELIABLE` QoS. Both nodes are running, the topic name exists, and zero messages flow.
3. **Roll back cleanly and verify real behavior.** Trigger the documented rollback to `2.3.2` (image digest *and* matching config together), confirm `/camera/depth/points` is delivering frames to the planner, and verify the canary completes a test move.
4. **Close the loop in CI.** Add a 20-line launch/health check that asserts subscriber message receipt (not just process startup) so that exact class of bug can never pass CI again.

That loop (*contain, diagnose across layers, recover cleanly, and harden the pipeline*) is the entire job in miniature.

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 03 · Incident playbook</p>
    <p class="diagram-heading">Contain, compare at the interface, roll back, and lock the gate in CI</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 248" role="img" aria-labelledby="rd3-incident-loop-title rd3-incident-loop-desc">
      <title id="rd3-incident-loop-title">Four-step Robotics DevOps incident response playbook</title>
      <desc id="rd3-incident-loop-desc">Step 01 pauses canary promotion and saves logs, focal Step 02 compares ROS 2 topic QoS against a known-good unit, Step 03 rolls back image and config together, and Step 04 adds a CI subscriber check.</desc>
      <defs>
        <pattern id="rd3-dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.85" class="dg-dot"/></pattern>
      </defs>
      <rect width="660" height="248" class="dg-bg"/>
      <rect width="660" height="248" fill="url(#rd3-dots)" opacity="0.55"/>
      <rect x="36" y="72" width="148" height="32" class="dg-zone"/>
      <rect x="184" y="72" width="148" height="32" class="dg-focal"/>
      <rect x="332" y="72" width="148" height="32" class="dg-zone"/>
      <rect x="480" y="72" width="148" height="32" class="dg-zone"/>
      <g text-anchor="middle">
        <text x="110" y="36" class="dg-tag">01</text><line x1="110" y1="44" x2="110" y2="64" class="dg-line"/>
        <text x="258" y="36" class="dg-tag-focal">02</text><line x1="258" y1="44" x2="258" y2="64" class="dg-line-accent"/>
        <text x="406" y="36" class="dg-tag">03</text><line x1="406" y1="44" x2="406" y2="64" class="dg-line"/>
        <text x="554" y="36" class="dg-tag">04</text><line x1="554" y1="44" x2="554" y2="64" class="dg-line"/>
      </g>
      <circle cx="110" cy="88" r="22" class="dg-mask"/><circle cx="110" cy="88" r="22" class="dg-node"/>
      <circle cx="258" cy="88" r="22" class="dg-mask"/><circle cx="258" cy="88" r="22" class="dg-focal"/>
      <circle cx="406" cy="88" r="22" class="dg-mask"/><circle cx="406" cy="88" r="22" class="dg-node"/>
      <circle cx="554" cy="88" r="22" class="dg-mask"/><circle cx="554" cy="88" r="22" class="dg-node"/>
      <g text-anchor="middle">
        <text x="110" y="92" class="dg-tag">HOLD</text>
        <text x="258" y="92" class="dg-tag-focal">DIFF</text>
        <text x="406" y="92" class="dg-tag">REV</text>
        <text x="554" y="92" class="dg-tag">TEST</text>
        <text x="110" y="138" class="dg-name">Stop promotion</text>
        <text x="110" y="156" class="dg-sub">freeze canary ring</text>
        <text x="110" y="172" class="dg-sub">capture logs first</text>
        <text x="258" y="138" class="dg-name-focal">Check boundary</text>
        <text x="258" y="156" class="dg-sub-focal">topic info -v / hz</text>
        <text x="258" y="172" class="dg-sub-focal">spot QoS mismatch</text>
        <text x="406" y="138" class="dg-name">Clean rollback</text>
        <text x="406" y="156" class="dg-sub">digest + config</text>
        <text x="406" y="172" class="dg-sub">verify test move</text>
        <text x="554" y="138" class="dg-name">Harden CI</text>
        <text x="554" y="156" class="dg-sub">assert subscriber</text>
        <text x="554" y="172" class="dg-sub">message receipt</text>
      </g>
      <line x1="20" y1="206" x2="640" y2="206" class="dg-rule"/>
      <circle cx="28" cy="224" r="6" class="dg-focal"/>
      <text x="42" y="228" class="dg-legend">Focal: interface diagnosis before blind restarts</text>
      <text x="640" y="228" text-anchor="end" class="dg-callout">Fixed bugs stay fixed forever.</text>
    </svg>
  </div>
  <figcaption><strong>Never restart away the crime scene.</strong> Grabbing <code>release.env</code> and checking topic QoS before restarting turns a mystery outage into a permanent CI regression check.</figcaption>
</figure>

---

## How do you transition into Robotics DevOps from Cloud DevOps, Robotics Software, or Embedded Engineering?

If you come from Cloud DevOps, put ROS 2 on real Linux edge hardware and learn device passthrough, DDS networking, and offline recovery. If you come from Robotics Software, containerize your stack and automate CI and rollback. If you come from Embedded, build automated CI, fleet inventory, and staged OTA rollouts on top of your board knowledge.

Almost nobody starts their career with "Robotics DevOps" on their university diploma. People arrive from three paths:

- **From Cloud / Platform DevOps:** you already know CI/CD, Docker, Terraform, Ansible, and Prometheus. Your blind spot is physical hardware. Buy a Raspberry Pi 5 or Jetson Orin Nano, wire up a cheap USB camera or RPLIDAR, run ROS 2 Jazzy in Docker, and experience DDS multicast quirks, `/dev` udev rules, and recovering from a mid-update power pull.
- **From Robotics Software:** you already understand ROS 2, sensors, transforms, and launch files. Your blind spot is repeatability and operations. Stop building on your host laptop: write multi-stage Dockerfiles, automate `colcon test` in GitHub Actions, provision a second machine with Ansible, and add Prometheus + Grafana monitoring.
- **From Embedded Linux / Firmware:** you already understand bootloaders, kernels, device trees, Yocto, and A/B partitions. Layer modern CI pipelines, container app delivery, and fleet-level rollout/observability on top. That combination is rare and very valuable.

**What about degrees and certifications?** Most employers ask for an engineering or CS degree *or* equivalent hands-on experience. Cloud or Docker certificates don't hurt, and ROS-Industrial training is genuinely practical, yet **one working hardware-to-CI-to-rollback project beats five badges every time.**

---

## What portfolio project proves you can do the job?

If I am reviewing your GitHub profile for a Robotics DevOps role, don't show me twenty half-finished tutorials. Build **one small end-to-end delivery system** and document the failure modes:

1. **A clean ROS 2 repo** (a sensor driver or bag publisher + a processing node + a diagnostic heartbeat node, with unit and launch tests).
2. **A CI workflow** (GitHub Actions) that lints, runs `colcon build` and `colcon test`, builds a slim multi-stage container stamped with `GIT_SHA`, generates an SBOM (e.g., with Syft), and pushes a digest-pinned release.
3. **Automated edge provisioning & deployment** using an Ansible playbook onto a real Raspberry Pi, Jetson, or spare Linux mini-PC (using an outbound WireGuard/Tailscale link if remote).
4. **A real health check and recorded rollback drill:** break a parameter in `v0.2.0`, show the health check catching the dead topic, and show automatic or one-command rollback to `v0.1.0`. (You can adapt the exact setup from [Deploying ROS in Production](/writing/ros-production-deployment/).)
5. **A one-page README + runbook** explaining your architecture, what your tests catch, what they *don't* catch yet, and how another engineer recovers the device.

---

## Can a Robotics DevOps Engineer work remotely?

Usually hybrid. CI pipelines, cloud infrastructure, Terraform, and fleet dashboards work fine from anywhere, while sensor bring-up, hardware-in-the-loop test benches, and power-cut update drills require either regular lab days or a well-instrumented remote hardware bench.

In early startups (`1 → 10` and `10 → 100` robots), expect two or three days a week near the robots and the hardware team. At larger companies with dedicated lab technicians, networked PDU power switches, and remote HIL racks, senior Robotics Infrastructure / Simulation Platform roles can be mostly or fully remote.

---

## Is Robotics DevOps a good long-term career?

Yes, and for a structural reason. Building a working prototype robot has never been easier thanks to open-source ROS 2 packages, commodity sensors, and Physical AI models. **Operating hundreds of those robots profitably and safely in customer sites is still where companies succeed or stall.**

Every warehouse AMR fleet, outdoor inspection robot, surgical or agricultural system, and defense platform needs repeatable builds, simulation benches, safe OTA updates, cost-controlled telemetry, and regulatory evidence. And unlike pure SaaS infrastructure, physical hardware integration and field recovery don't get automated away by a single cloud checkbox.

---

## When should a robotics startup hire its first Robotics DevOps Engineer?

Hire when software delivery starts slowing down product or customer growth: usually as pilots move past the first handful of robots into multiple customer sites, when releases depend on one engineer SSHing into machines by hand, or when core robotics engineers spend half their week on deployment and field firefighting.

In terms of [fleet scaling stages](/writing/scaling-robot-fleets/), a seed team at `0 → 1` can share basic CI habits ([day-one startup setup here](/writing/robotics-startup-ci-cd/)). Between **`1 → 10` and `10 → 100` robots**, not having a dedicated owner for builds, releases, and fleet visibility becomes a tax on the entire company.

When you interview candidates, skip trivia about obscure Kubernetes flags and ask one real scenario:

> *"We tested a new perception container in simulation and on one lab robot. We rolled it out to five canary robots at a customer warehouse, and two of them stopped publishing detections while three work fine. Walk me through your first 30 minutes: what do you do to protect the site, what do you check first, who makes the rollback call, and what do you change afterward?"*

A great Robotics DevOps candidate immediately talks about pausing the rollout, preserving logs before rebooting, checking hardware/L4T/firmware/config drift between the two failing units and the three working ones, rolling back app + config together, and turning the gap into an automated gate.

That mindset ([people first, process next, tools last](/how-i-work.html#principles)) is what keeps real fleets running.

Planning your first Robotics DevOps hire, or building your path into the role? Take a look at [how I work with robotics teams](/work.html), watch my [ROSCon India talk on automating ROS deployments](/talks/roscon-india-2023/), or reach out on [LinkedIn](https://www.linkedin.com/in/ragesh-ramachandran/).

---

### Further reading

- Hands-on companion guides on this site: [Deploying ROS in Production](/writing/ros-production-deployment/) · [Scaling Robot Fleets: What Breaks at 1, 10, 100, and 1,000](/writing/scaling-robot-fleets/) · [Docker on NVIDIA Jetson Orin](/writing/jetson-orin-docker-base-image/) · [The Production Linux Stack for Robotics](/writing/production-linux-stack-robotics/)
- Background reading on the emerging role: Sravan Prakash’s [Robotics DevOps Engineer – Skills and Responsibilities](https://entri.app/blog/robotics-devops-engineer-skills-roles-responsibilities/) on Entri (the field incident, learning order, portfolio build, and hiring guidance above come from my own fleet work)
- ROS 2 fundamentals: [Official ROS 2 Jazzy documentation](https://docs.ros.org/en/jazzy/) · [DORA software delivery metrics](https://dora.dev/)
