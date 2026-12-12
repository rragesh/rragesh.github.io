---
title: "What Is a Linux Container? Start Without Docker"
seoTitle: "What Is a Linux Container? Linux Containers Without Docker"
description: "Learn what a Linux container really is: namespaces, cgroups, and OverlayFS explained visually, how to run one without Docker, and what Docker and Podman add."
summary: "Part 1 of 2. Build a clear mental model of Linux processes, namespaces, cgroups, and OverlayFS, run a container without Docker or Podman, and see what engines add."
group: container-fundamentals
author: Ragesh Ramachandran
order: 1
faq:
  - question: Can you run a Linux container without Docker or Podman?
    answer: "Yes. Linux containers are regular Linux processes isolated by kernel namespaces, bounded by control groups (cgroups), and given a separate root directory. You can create one directly with standard Linux utilities like unshare and chroot or pivot_root, or with lightweight tools like systemd-nspawn, runc, or crun."
  - question: Are Linux containers lightweight virtual machines?
    answer: "No. A virtual machine emulates hardware and boots its own separate guest operating system kernel. A Linux container is one or more ordinary processes running directly on the host’s existing Linux kernel, with private views of files, process IDs, and networking."
  - question: Why can an Alpine or Ubuntu container run on Fedora, while macOS and Windows need a VM?
    answer: "Containers bring their own user-space files (shells, libraries, package managers) and talk to the host’s Linux kernel through standard Linux system calls. Any compatible Linux host already has that kernel; macOS and Windows run different kernels, so container tools start a small Linux virtual machine behind the scenes."
  - question: What is the difference between an OCI container image and a running container?
    answer: "An OCI image is an inert package on disk made of read-only filesystem layers plus a small JSON configuration file. A container is a live Linux process started from that image, with a thin writable scratch layer on top that disappears when the container is removed."
  - question: What is the difference between Docker and Podman?
    answer: "Both build and run the same standard OCI images and hand container execution to low-level OCI runtimes like runc or crun. Docker’s CLI sends requests to a long-running background daemon (dockerd and containerd), whereas Podman is daemonless and forks container processes directly under your user session or systemd."
---

If you go looking through the Linux kernel source code for a thing called a `container`, you won't find one.

That surprises almost everyone the first time they hear it, because the word *container* sounds like a solid box—a tiny virtual computer sitting inside your real computer. Once you picture a tiny computer, everything else feels mysterious: *How can it boot in fifty milliseconds? Why can an Ubuntu container run on an Alpine or Fedora laptop? And what on earth are Docker and Podman actually doing?*

Drop the "mini computer" picture and replace it with a simpler truth:

> **A Linux container is an ordinary Linux process with blinders on its eyes (`namespaces`), a spending limit on its wallet (`cgroups`), and its own starting folder (`/`).**

Because the Linux kernel itself provides all three mechanisms, **you do not need Docker or Podman to run a container**. Docker and Podman are wonderfully practical power tools that fetch images, wire up networks, and make those Linux features pleasant to use every day—yet underneath, Linux is doing the isolation.

This is **Part 1 of a two-part visual reference** written so you never have to relearn container fundamentals when tools change. Once one container makes complete sense here, [Part 2: What Is Kubernetes? From One Container to a Cluster](/writing/kubernetes-from-scratch/) picks up the exact same web server and shows how a cluster runs and heals multiple copies across machines.

**In this guide:**
- [Start with a program, a process, and one shared kernel](#start-with-a-program-a-process-and-one-shared-kernel)
- [The four Linux building blocks inside every container](#the-four-linux-building-blocks-inside-every-container)
- [Namespaces: changing what a process can see](#namespaces-changing-what-a-process-can-see)
- [Control groups (`cgroups`): capping what a process can spend](#control-groups-cgroups-capping-what-a-process-can-spend)
- [Run a real container without Docker or Podman](#run-a-real-container-without-docker-or-podman)
- [Image vs. container: how OverlayFS shares files safely](#image-vs-container-how-overlayfs-shares-files-safely)
- [What Docker and Podman actually add (and how they differ)](#what-docker-and-podman-actually-add-and-why-they-differ)
- [How `-p 8080:80` reaches an isolated container](#how--p-808080-reaches-an-isolated-container)
- [Frequently asked questions](#frequently-asked-questions)

---

## Start with a program, a process, and one shared kernel

Before touching containers, separate three everyday words:

- A **program** is a file sitting quietly on disk, such as `/usr/sbin/nginx` or `/bin/sh`. On its own, it uses zero CPU and zero RAM.
- A **process** is a live running instance of that program in memory, given a numeric **process ID (`PID`)** by the operating system. Open three terminal windows and you have three separate shell processes running from the same `/bin/sh` binary.
- The **kernel** is the core of the operating system. User programs never talk directly to CPU cores, RAM chips, SSD blocks, or Wi-Fi cards; whenever a process wants to read a file, allocate memory, or open a network port, it asks the kernel through a **system call (`syscall`)**.

Here is the single biggest difference between a **virtual machine (VM)** and a **Linux container**:

- A **virtual machine** uses a hypervisor to simulate virtual hardware (virtual CPU, virtual disk, virtual network card) and boots an entire **guest operating system kernel** inside each VM. That strong hardware boundary is great when you need to run Windows on Linux, boot an older kernel, or isolate untrusted tenants—at the cost of extra memory and boot time for every guest kernel.
- A **Linux container** skips virtual hardware and skips booting a guest kernel. Every container on a Linux machine is just a group of processes making system calls to the **one Linux kernel already running on the host**.

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 01 · Architecture comparison</p>
    <p class="diagram-heading">Virtual machines isolate hardware; containers isolate processes</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 340" role="img" aria-labelledby="c1-vm-vs-container-title c1-vm-vs-container-desc">
      <title id="c1-vm-vs-container-title">Virtual machines versus Linux containers</title>
      <desc id="c1-vm-vs-container-desc">Side-by-side comparison: two virtual machines each run a separate guest kernel over a hypervisor, while two Linux containers bring separate user-space files and share one host Linux kernel.</desc>
      <defs>
        <pattern id="c1-dots" width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.85" class="dg-dot"/>
        </pattern>
        <marker id="c1-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow"/>
        </marker>
        <marker id="c1-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-accent"/>
        </marker>
      </defs>
      <rect width="660" height="340" class="dg-bg"/>
      <rect width="660" height="340" fill="url(#c1-dots)" opacity="0.55"/>
      <rect x="20" y="20" width="296" height="264" rx="8" class="dg-zone"/>
      <rect x="32" y="24" width="124" height="12" rx="2" class="dg-mask"/>
      <text x="94" y="33" text-anchor="middle" class="dg-tag">VIRTUAL MACHINES</text>
      <rect x="344" y="20" width="296" height="264" rx="8" class="dg-zone"/>
      <rect x="356" y="24" width="124" height="12" rx="2" class="dg-mask"/>
      <text x="418" y="33" text-anchor="middle" class="dg-tag-focal">LINUX CONTAINERS</text>
      <line x1="98" y1="148" x2="98" y2="164" class="dg-line" marker-end="url(#c1-arrow)"/>
      <line x1="238" y1="148" x2="238" y2="164" class="dg-line" marker-end="url(#c1-arrow)"/>
      <line x1="422" y1="148" x2="422" y2="164" class="dg-line-accent" marker-end="url(#c1-arrow-accent)"/>
      <line x1="562" y1="148" x2="562" y2="164" class="dg-line-accent" marker-end="url(#c1-arrow-accent)"/>
      <rect x="36" y="52" width="124" height="96" rx="6" class="dg-mask"/>
      <rect x="36" y="52" width="124" height="96" rx="6" class="dg-node"/>
      <text x="98" y="74" text-anchor="middle" class="dg-name">VM A</text>
      <text x="98" y="92" text-anchor="middle" class="dg-sub">App + OS libs</text>
      <rect x="44" y="108" width="108" height="32" rx="4" class="dg-node-muted"/>
      <text x="98" y="128" text-anchor="middle" class="dg-sub">Guest kernel</text>
      <rect x="176" y="52" width="124" height="96" rx="6" class="dg-mask"/>
      <rect x="176" y="52" width="124" height="96" rx="6" class="dg-node"/>
      <text x="238" y="74" text-anchor="middle" class="dg-name">VM B</text>
      <text x="238" y="92" text-anchor="middle" class="dg-sub">App + OS libs</text>
      <rect x="184" y="108" width="108" height="32" rx="4" class="dg-node-muted"/>
      <text x="238" y="128" text-anchor="middle" class="dg-sub">Guest kernel</text>
      <rect x="36" y="164" width="264" height="44" rx="6" class="dg-mask"/>
      <rect x="36" y="164" width="264" height="44" rx="6" class="dg-node-muted"/>
      <text x="168" y="183" text-anchor="middle" class="dg-name">Hypervisor</text>
      <text x="168" y="199" text-anchor="middle" class="dg-sub">virtualizes CPU, RAM, disk</text>
      <rect x="36" y="224" width="264" height="44" rx="6" class="dg-mask"/>
      <rect x="36" y="224" width="264" height="44" rx="6" class="dg-node-muted"/>
      <text x="168" y="243" text-anchor="middle" class="dg-name">Host hardware</text>
      <text x="168" y="259" text-anchor="middle" class="dg-sub">physical CPU · RAM · NIC</text>
      <rect x="360" y="52" width="124" height="96" rx="6" class="dg-mask"/>
      <rect x="360" y="52" width="124" height="96" rx="6" class="dg-node"/>
      <rect x="368" y="60" width="36" height="12" rx="2" class="dg-chip"/>
      <text x="386" y="69" text-anchor="middle" class="dg-tag">PROC</text>
      <text x="422" y="96" text-anchor="middle" class="dg-name">Web server</text>
      <text x="422" y="114" text-anchor="middle" class="dg-sub">Nginx + Alpine</text>
      <text x="422" y="132" text-anchor="middle" class="dg-sub">no guest kernel</text>
      <rect x="500" y="52" width="124" height="96" rx="6" class="dg-mask"/>
      <rect x="500" y="52" width="124" height="96" rx="6" class="dg-node"/>
      <rect x="508" y="60" width="36" height="12" rx="2" class="dg-chip"/>
      <text x="526" y="69" text-anchor="middle" class="dg-tag">PROC</text>
      <text x="562" y="96" text-anchor="middle" class="dg-name">Worker job</text>
      <text x="562" y="114" text-anchor="middle" class="dg-sub">Python + Debian</text>
      <text x="562" y="132" text-anchor="middle" class="dg-sub">no guest kernel</text>
      <rect x="360" y="164" width="264" height="44" rx="6" class="dg-mask"/>
      <rect x="360" y="164" width="264" height="44" rx="6" class="dg-focal"/>
      <text x="492" y="183" text-anchor="middle" class="dg-name-focal">Shared Linux kernel</text>
      <text x="492" y="199" text-anchor="middle" class="dg-sub-focal">syscalls · namespaces · cgroups</text>
      <rect x="360" y="224" width="264" height="44" rx="6" class="dg-mask"/>
      <rect x="360" y="224" width="264" height="44" rx="6" class="dg-node-muted"/>
      <text x="492" y="243" text-anchor="middle" class="dg-name">Host hardware</text>
      <text x="492" y="259" text-anchor="middle" class="dg-sub">physical CPU · RAM · NIC</text>
      <line x1="20" y1="300" x2="640" y2="300" class="dg-rule"/>
      <rect x="20" y="312" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="40" y="321" class="dg-legend">Focal: one shared Linux kernel</text>
      <rect x="216" y="312" width="14" height="10" rx="2" class="dg-node"/>
      <text x="236" y="321" class="dg-legend">Isolated workload</text>
      <text x="640" y="321" text-anchor="end" class="dg-callout">Starting a container simply starts a process.</text>
    </svg>
  </div>
  <figcaption><strong>No second kernel boots.</strong> Each container brings its own user-space files (such as Alpine or Debian libraries) and asks the host's existing Linux kernel to open files, schedule CPU time, and send network packets.</figcaption>
</figure>

This single diagram answers three questions that trip beginners up for months:

1. **Why do containers start in milliseconds?** Because nothing is booting. Linux just starts your process.
2. **How can a Debian or Alpine container run on an Ubuntu or Fedora host?** Because Linux distributions differ in their *user-space files* (shells, package managers, C libraries), while sharing the same Linux kernel system-call interface.
3. **How do Docker Desktop or Podman Machine run Linux containers on macOS or Windows?** macOS (`XNU`) and Windows (`NT`) don't have a Linux kernel—so those tools quietly boot *one* small Linux virtual machine in the background and run all your Linux containers inside that shared Linux VM. (And on robots or GPU servers, sharing the host kernel is why a container still depends on compatible host kernel drivers—see [the Jetson Orin base-image guide](/writing/jetson-orin-docker-base-image/) for what happens when they mismatch.)

---

## The four Linux building blocks inside every container

When an engine "creates a container," it isn't flipping a single magic switch. It is configuring **four independent Linux kernel features** around a process before handing control to your program:

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 02 · Layer stack</p>
    <p class="diagram-heading">What Linux combines around an ordinary process</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 316" role="img" aria-labelledby="c2-container-layers-title c2-container-layers-desc">
      <title id="c2-container-layers-title">Four Linux mechanisms that form a container</title>
      <desc id="c2-container-layers-desc">Four stacked layers from top to bottom: syscall and capability guardrails, an isolated root filesystem with OverlayFS, control group resource budgets, and Linux namespaces for private views.</desc>
      <defs>
        <pattern id="c2-dots" width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.85" class="dg-dot"/>
        </pattern>
      </defs>
      <rect width="660" height="316" class="dg-bg"/>
      <rect width="660" height="316" fill="url(#c2-dots)" opacity="0.55"/>
      <text x="48" y="34" text-anchor="middle" class="dg-tag">PROCESS</text>
      <line x1="48" y1="48" x2="48" y2="248" class="dg-line"/>
      <polygon points="44,52 52,52 48,44" class="dg-arrow"/>
      <text x="48" y="266" text-anchor="middle" class="dg-tag">KERNEL</text>
      <rect x="96" y="40" width="544" height="52" rx="4" class="dg-mask"/>
      <rect x="96" y="40" width="544" height="52" rx="4" class="dg-node"/>
      <text x="112" y="70" class="dg-tag">L4 · GUARDRAILS</text>
      <text x="236" y="70" class="dg-name">Capabilities, seccomp &amp; LSM</text>
      <text x="624" y="70" text-anchor="end" class="dg-sub">blocks dangerous syscalls</text>
      <rect x="96" y="96" width="544" height="52" rx="4" class="dg-mask"/>
      <rect x="96" y="96" width="544" height="52" rx="4" class="dg-node"/>
      <text x="112" y="126" class="dg-tag">L3 · FILESYSTEM</text>
      <text x="236" y="126" class="dg-name">Root directory (/) &amp; OverlayFS</text>
      <text x="624" y="126" text-anchor="end" class="dg-sub">pivot_root · layered mounts</text>
      <rect x="96" y="152" width="544" height="52" rx="4" class="dg-mask"/>
      <rect x="96" y="152" width="544" height="52" rx="4" class="dg-node"/>
      <text x="112" y="182" class="dg-tag">L2 · BUDGETS</text>
      <text x="236" y="182" class="dg-name">Control groups (cgroups v2)</text>
      <text x="624" y="182" text-anchor="end" class="dg-sub">RAM, CPU &amp; PID ceilings</text>
      <rect x="96" y="208" width="544" height="52" rx="4" class="dg-mask"/>
      <rect x="96" y="208" width="544" height="52" rx="4" class="dg-focal"/>
      <text x="112" y="238" class="dg-tag-focal">L1 · VISIBILITY</text>
      <text x="236" y="238" class="dg-name-focal">Linux namespaces</text>
      <text x="624" y="238" text-anchor="end" class="dg-sub-focal">what the process can see</text>
      <line x1="20" y1="280" x2="640" y2="280" class="dg-rule"/>
      <rect x="20" y="292" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="40" y="301" class="dg-legend">Focal: private kernel views</text>
      <text x="640" y="301" text-anchor="end" class="dg-callout">Each piece is optional—tools mix and match them.</text>
    </svg>
  </div>
  <figcaption><strong>Four distinct jobs, not one monolith.</strong> Because these four kernel mechanisms are separate, a container tool can isolate the filesystem while deliberately sharing the host network (<code>--network host</code>), or cap memory without hiding processes.</figcaption>
</figure>

Let's look closely at the two mechanisms people mix up most often—**namespaces** and **cgroups**—before running a container by hand.

---

## Namespaces: changing what a process can see

Normally, a new process inherits the host's global view of the machine: every running PID, every mounted disk, every network interface, and the host's hostname. A [Linux namespace](https://man7.org/linux/man-pages/man7/namespaces.7.html) wraps one of those global resources so a group of processes sees its own private copy instead.

Take a **PID namespace**. When Linux starts a shell inside a new PID namespace, **that single process has two process IDs at the same time**:

- From the **host's point of view**, it is just another process in the main table—say `PID 4270`—sitting right beside your browser, SSH daemon, and terminal.
- From **inside the new namespace**, that exact same shell is `PID 1`, and processes outside its namespace do not appear in its process list.

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 03 · Paired scope view</p>
    <p class="diagram-heading">One running shell, two different process IDs</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 288" role="img" aria-labelledby="c3-pid-namespace-title c3-pid-namespace-desc">
      <title id="c3-pid-namespace-title">Host process view versus container PID namespace view</title>
      <desc id="c3-pid-namespace-desc">The host kernel sees systemd as PID 1, sshd as PID 1842, and the container shell as PID 4270; inside the child PID namespace, that same shell sees itself as PID 1 and cannot see host processes.</desc>
      <defs>
        <pattern id="c3-dots" width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.85" class="dg-dot"/>
        </pattern>
        <marker id="c3-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-accent"/>
        </marker>
      </defs>
      <rect width="660" height="288" class="dg-bg"/>
      <rect width="660" height="288" fill="url(#c3-dots)" opacity="0.55"/>
      <rect x="20" y="20" width="276" height="216" rx="8" class="dg-zone"/>
      <rect x="32" y="24" width="144" height="12" rx="2" class="dg-mask"/>
      <text x="104" y="33" text-anchor="middle" class="dg-tag">HOST VIEW · PS AUX</text>
      <rect x="44" y="140" width="228" height="80" rx="6" class="dg-zone-dashed"/>
      <rect x="56" y="144" width="136" height="12" rx="2" class="dg-mask"/>
      <text x="124" y="153" text-anchor="middle" class="dg-tag-focal">CHILD PID NAMESPACE</text>
      <rect x="384" y="20" width="256" height="216" rx="8" class="dg-zone"/>
      <rect x="396" y="24" width="164" height="12" rx="2" class="dg-mask"/>
      <text x="478" y="33" text-anchor="middle" class="dg-tag-focal">INSIDE VIEW · /PROC</text>
      <line x1="260" y1="186" x2="400" y2="186" class="dg-line-accent" marker-end="url(#c3-arrow-accent)"/>
      <rect x="304" y="164" width="72" height="14" rx="2" class="dg-mask"/>
      <text x="340" y="174" text-anchor="middle" class="dg-edge-focal">SAME TASK</text>
      <rect x="44" y="52" width="228" height="36" rx="4" class="dg-mask"/>
      <rect x="44" y="52" width="228" height="36" rx="4" class="dg-node-muted"/>
      <text x="56" y="74" class="dg-sub">PID 1 · systemd (host init)</text>
      <rect x="44" y="96" width="228" height="36" rx="4" class="dg-mask"/>
      <rect x="44" y="96" width="228" height="36" rx="4" class="dg-node-muted"/>
      <text x="56" y="118" class="dg-sub">PID 1842 · sshd (host daemon)</text>
      <rect x="56" y="166" width="204" height="40" rx="4" class="dg-mask"/>
      <rect x="56" y="166" width="204" height="40" rx="4" class="dg-focal"/>
      <text x="68" y="190" class="dg-sub-focal">PID 4270 · /bin/sh</text>
      <rect x="400" y="52" width="224" height="80" rx="4" class="dg-mask"/>
      <rect x="400" y="52" width="224" height="80" rx="4" class="dg-ghost"/>
      <text x="512" y="86" text-anchor="middle" class="dg-name">Host processes hidden</text>
      <text x="512" y="106" text-anchor="middle" class="dg-sub">PIDs 1 &amp; 1842 not visible</text>
      <rect x="400" y="166" width="224" height="40" rx="4" class="dg-mask"/>
      <rect x="400" y="166" width="224" height="40" rx="4" class="dg-focal"/>
      <text x="416" y="190" class="dg-sub-focal">PID 1 · /bin/sh</text>
      <line x1="20" y1="252" x2="640" y2="252" class="dg-rule"/>
      <rect x="20" y="264" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="40" y="273" class="dg-legend">Same process in kernel memory</text>
      <rect x="232" y="264" width="14" height="10" rx="2" class="dg-ghost"/>
      <text x="252" y="273" class="dg-legend">Outside namespace visibility</text>
    </svg>
  </div>
  <figcaption><strong>Asymmetric visibility by design.</strong> An administrator on the host can see (and kill or inspect) every containerized process using normal Linux tools like <code>ps</code>, <code>top</code>, or <code>strace</code>. Inside the container, the host's process tree is out of sight.</figcaption>
</figure>

Linux uses a small family of namespaces, each covering one slice of the system:

| Namespace | What it isolates | Practical effect for your app |
| --- | --- | --- |
| **Mount (`mnt`)** | Mount table and root directory (`/`) | Opening `/etc/os-release` reads the container's files, not the host's. |
| **Process ID (`pid`)** | Process number space | Your entrypoint runs as `PID 1` inside the container and can't see host processes. |
| **Network (`net`)** | Interfaces, routing tables, port numbers | Five Nginx containers can all bind port `80` in their own network namespaces without colliding. |
| **UTS (`uts`)** | Hostname and NIS domain | Each container can report its own hostname (`uname -n`) without renaming the host. |
| **IPC (`ipc`)** | Shared memory and POSIX message queues | Processes only share IPC segments with teammates in the same IPC namespace. |
| **User (`user`)** | User and group ID mapping (`UID`/`GID`) | Lets an unprivileged host user (`UID 1000`) act as `UID 0` *inside* a **rootless** container without gaining root on the host. |

*(Modern kernels also include `cgroup` and `time` namespaces so containers see clean cgroup paths and isolated monotonic/boot clocks.)*

---

## Control groups (`cgroups`): capping what a process can spend

Namespaces decide **what a process can see**. They do nothing at all to stop a runaway `while True` loop or memory leak inside a container from eating 100% of your host's RAM and starving every neighbor on the machine.

Resource budgets belong to a completely separate Linux subsystem: [**control groups (`cgroups v2`)**](https://docs.kernel.org/admin-guide/cgroup-v2.html). Linux exposes cgroups as a virtual filesystem under `/sys/fs/cgroup`. Put a process's PID into a cgroup directory, write limits into plain text files in that directory, and the kernel enforces them:

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 04 · Resource budgets</p>
    <p class="diagram-heading">Memory hits a hard cliff; CPU hits a speed governor</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 256" role="img" aria-labelledby="c4-cgroup-budgets-title c4-cgroup-budgets-desc">
      <title id="c4-cgroup-budgets-title">Linux cgroup v2 memory, CPU, and process limits</title>
      <desc id="c4-cgroup-budgets-desc">Three cgroup v2 controls: memory.max enforces a hard 256 MiB ceiling that triggers OOM kill if exceeded, cpu.max throttles CPU time above 50 ms per 100 ms period without killing the process, and pids.max caps total tasks.</desc>
      <defs>
        <pattern id="c4-dots" width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.85" class="dg-dot"/>
        </pattern>
      </defs>
      <rect width="660" height="256" class="dg-bg"/>
      <rect width="660" height="256" fill="url(#c4-dots)" opacity="0.55"/>
      <text x="20" y="28" class="dg-tag">/SYS/FS/CGROUP/HELLO-WEB.SCOPE</text>
      <text x="20" y="64" class="dg-name">Memory ceiling</text>
      <text x="20" y="80" class="dg-sub">memory.max = 256M</text>
      <rect x="188" y="44" width="320" height="40" rx="4" class="dg-mask"/>
      <rect x="188" y="44" width="320" height="40" rx="4" class="dg-node-muted"/>
      <rect x="188" y="44" width="200" height="40" rx="4" class="dg-focal"/>
      <text x="200" y="68" class="dg-sub-focal">160 MiB in use</text>
      <line x1="508" y1="36" x2="508" y2="92" class="dg-line-accent"/>
      <text x="520" y="62" class="dg-name-focal">Hard wall</text>
      <text x="520" y="78" class="dg-sub">Exceed → OOM kill</text>
      <text x="20" y="132" class="dg-name">CPU time quota</text>
      <text x="20" y="148" class="dg-sub">cpu.max = 50000 100000</text>
      <rect x="188" y="112" width="320" height="40" rx="4" class="dg-mask"/>
      <rect x="188" y="112" width="320" height="40" rx="4" class="dg-node-muted"/>
      <rect x="188" y="112" width="160" height="40" rx="4" class="dg-link-box"/>
      <text x="200" y="136" class="dg-sub">50 ms / 100 ms</text>
      <line x1="348" y1="104" x2="348" y2="160" class="dg-line-link"/>
      <text x="520" y="130" class="dg-name">Soft governor</text>
      <text x="520" y="146" class="dg-sub">Exceed → throttled</text>
      <text x="20" y="196" class="dg-name">Task count</text>
      <text x="20" y="212" class="dg-sub">pids.max = 64</text>
      <rect x="188" y="180" width="320" height="36" rx="4" class="dg-mask"/>
      <rect x="188" y="180" width="320" height="36" rx="4" class="dg-node-muted"/>
      <rect x="188" y="180" width="64" height="36" rx="4" class="dg-node"/>
      <text x="264" y="202" class="dg-sub">12 / 64 tasks</text>
      <text x="520" y="196" class="dg-name">Fork cap</text>
      <text x="520" y="212" class="dg-sub">Exceed → fork fails</text>
    </svg>
  </div>
  <figcaption><strong>Know how each limit fails.</strong> Exceeding <code>memory.max</code> invokes the kernel Out-Of-Memory (OOM) killer (<code>Exit 137</code>). Exceeding <code>cpu.max</code> simply pauses the container until the next 100 ms window—making it slower, not dead.</figcaption>
</figure>

Remembering how those two limits behave (`memory.max` kills; `cpu.max` slows down) will save you hours of debugging later when your containers run inside Kubernetes in Part 2.

---

## Run a real container without Docker or Podman

Let's prove the core claim of this guide. If a container is just a Linux process with private namespaces, its own `/` root directory, and optional cgroup limits, we should be able to start one with standard Linux utilities—no `dockerd`, no `podman`, no container registry.

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 05 · Steps</p>
    <p class="diagram-heading">How Linux creates a container in four plain steps</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 256" role="img" aria-labelledby="c5-linux-by-hand-title c5-linux-by-hand-desc">
      <title id="c5-linux-by-hand-title">Four steps to run a Linux container without Docker or Podman</title>
      <desc id="c5-linux-by-hand-desc">Step 01 prepares a minimal rootfs folder; focal Step 02 calls unshare to create private namespaces; Step 03 swaps root and mounts proc; Step 04 places the host PID into a cgroup.</desc>
      <defs>
        <pattern id="c5-dots" width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.85" class="dg-dot"/>
        </pattern>
      </defs>
      <rect width="660" height="256" class="dg-bg"/>
      <rect width="660" height="256" fill="url(#c5-dots)" opacity="0.55"/>
      <rect x="36" y="76" width="148" height="32" class="dg-zone"/>
      <rect x="184" y="76" width="148" height="32" class="dg-focal"/>
      <rect x="332" y="76" width="148" height="32" class="dg-zone"/>
      <rect x="480" y="76" width="148" height="32" class="dg-zone"/>
      <g text-anchor="middle">
        <text x="110" y="36" class="dg-tag">01</text>
        <line x1="110" y1="44" x2="110" y2="64" class="dg-line"/>
        <text x="258" y="36" class="dg-tag-focal">02</text>
        <line x1="258" y1="44" x2="258" y2="64" class="dg-line-accent"/>
        <text x="406" y="36" class="dg-tag">03</text>
        <line x1="406" y1="44" x2="406" y2="64" class="dg-line"/>
        <text x="554" y="36" class="dg-tag">04</text>
        <line x1="554" y1="44" x2="554" y2="64" class="dg-line"/>
      </g>
      <circle cx="110" cy="92" r="24" class="dg-mask"/>
      <circle cx="110" cy="92" r="24" class="dg-node"/>
      <g transform="translate(98 80)" class="dg-icon" aria-hidden="true">
        <path d="M12 3l8 4.5v9l-8 4.5l-8 -4.5v-9l8 -4.5"/>
        <path d="M12 12l8 -4.5M12 12v9M12 12l-8 -4.5"/>
      </g>
      <circle cx="258" cy="92" r="24" class="dg-mask"/>
      <circle cx="258" cy="92" r="24" class="dg-focal"/>
      <g transform="translate(246 80)" class="dg-icon-focal" aria-hidden="true">
        <path d="M12 3a12 12 0 0 0 8.5 3a12 12 0 0 1 -8.5 15a12 12 0 0 1 -8.5 -15a12 12 0 0 0 8.5 -3"/>
      </g>
      <circle cx="406" cy="92" r="24" class="dg-mask"/>
      <circle cx="406" cy="92" r="24" class="dg-node"/>
      <g transform="translate(394 80)" class="dg-icon" aria-hidden="true">
        <path d="M5 4h4l3 3h7a2 2 0 0 1 2 2v8a2 2 0 0 1 -2 2h-14a2 2 0 0 1 -2 -2v-11a2 2 0 0 1 2 -2"/>
      </g>
      <circle cx="554" cy="92" r="24" class="dg-mask"/>
      <circle cx="554" cy="92" r="24" class="dg-node"/>
      <g transform="translate(542 80)" class="dg-icon" aria-hidden="true">
        <path d="M4 8h16M4 16h16M9 5v6M15 13v6"/>
      </g>
      <g text-anchor="middle">
        <text x="110" y="144" class="dg-name">Prepare rootfs</text>
        <text x="110" y="162" class="dg-sub">folder + busybox</text>
        <text x="110" y="178" class="dg-sub">user-space files</text>
        <text x="258" y="144" class="dg-name-focal">Unshare views</text>
        <text x="258" y="162" class="dg-sub-focal">unshare --pid --net</text>
        <text x="258" y="178" class="dg-sub-focal">--uts --mount</text>
        <text x="406" y="144" class="dg-name">Swap / &amp; /proc</text>
        <text x="406" y="162" class="dg-sub">chroot / pivot_root</text>
        <text x="406" y="178" class="dg-sub">fresh /proc mount</text>
        <text x="554" y="144" class="dg-name">Cap resources</text>
        <text x="554" y="162" class="dg-sub">write PID into</text>
        <text x="554" y="178" class="dg-sub">/sys/fs/cgroup</text>
      </g>
      <line x1="20" y1="212" x2="640" y2="212" class="dg-rule"/>
      <circle cx="28" cy="232" r="6" class="dg-focal"/>
      <text x="42" y="236" class="dg-legend">Focal: kernel namespace syscall</text>
      <text x="640" y="236" text-anchor="end" class="dg-callout">Every container runtime automates this exact dance.</text>
    </svg>
  </div>
  <figcaption><strong>No daemon required.</strong> Tools like <code>runc</code>, <code>crun</code>, and <code>systemd-nspawn</code> execute a hardened version of these four kernel steps before running your application.</figcaption>
</figure>

On any disposable Linux VM with `busybox` (a single self-contained binary holding common Unix tools) and `unshare` (part of standard `util-linux`), these ten lines create a working container with its own `/` filesystem, hostname, PID table, and private network stack:

```sh
rootfs=$(mktemp -d /tmp/tiny-container.XXXXXX)
mkdir -p "$rootfs/bin" "$rootfs/proc"
cp "$(command -v busybox)" "$rootfs/bin/busybox"
sudo chroot "$rootfs" /bin/busybox --install -s /bin

sudo unshare --uts --pid --net --mount --fork chroot "$rootfs" /bin/sh -c '
  mount -t proc proc /proc
  hostname tiny-container
  printf "Hostname: %s | Shell PID: %s | Kernel: %s\n" "$(hostname)" "$$" "$(uname -r)"
  ps -o pid,ppid,comm
  ip link
'
```

Look at what prints inside that shell:

- **Hostname:** `tiny-container` (while your VM's real hostname is untouched, thanks to `--uts`).
- **Shell PID:** `1`, and `ps` lists *only* `1 sh` and `ps` (`--pid` + the fresh `/proc` mount).
- **Files:** `ls /` inside that shell shows only `bin` and `proc`—your host's `/home` and `/etc` aren't in its tree.
- **Network:** `ip link` shows only an isolated loopback (`lo`) interface; none of the host's Ethernet or Wi-Fi adapters are visible (`--net`).
- **Kernel:** `uname -r` prints the **exact same kernel version** as the host outside.

> **Production hardening note:** `chroot` keeps the example short and readable. Real container runtimes (`runc`, `crun`, and [`systemd-nspawn`](https://www.freedesktop.org/software/systemd/man/latest/systemd-nspawn.html)) use [`pivot_root(2)`](https://man7.org/linux/man-pages/man2/pivot_root.2.html) so a process cannot climb back to the old root, drop Linux capabilities (`CAP_SYS_ADMIN`, `CAP_NET_RAW`), and apply `seccomp` filters so a compromised process inside the container has far fewer kernel levers to pull.

---

## Image vs. container: how OverlayFS shares files safely

Building `$rootfs` by hand proved that Linux doesn't need Docker. It also revealed why doing it by hand gets old fast: if you want ten teammates (or fifty servers) to run the exact same web server, Python interpreter, and TLS certificates, copying directories around by hand becomes messy.

That packaging problem is what an **[OCI container image](https://opencontainers.org/about/overview/)** solves. An image is **not** a running container. On disk, an OCI image is remarkably mundane:

1. One or more **read-only tar archives ("layers")**—for example, a base Alpine filesystem layer, an Nginx package layer, and your `nginx.conf` layer.
2. A small **JSON config file** recording defaults such as the command to start (`["nginx", "-g", "daemon off;"]`), working directory, and environment variables.

When you start two containers from that one Nginx image, Linux doesn't duplicate 100 MB of files twice. Instead, a union filesystem called **OverlayFS** stacks a thin, empty **writable scratchpad (`upperdir`)** on top of the shared **read-only image layers (`lowerdir`)**, presenting one unified `/` directory (`merged`) to each container:

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 06 · Layer stack &amp; storage</p>
    <p class="diagram-heading">Shared read-only image layers, ephemeral scratchpads, and volumes</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 328" role="img" aria-labelledby="c6-image-overlayfs-title c6-image-overlayfs-desc">
      <title id="c6-image-overlayfs-title">OverlayFS image layers, container scratch layers, and persistent volumes</title>
      <desc id="c6-image-overlayfs-desc">Container A and Container B each have their own ephemeral writable upperdir stacked over one shared read-only OCI image, while a persistent volume mounts directly into Container B and survives container removal.</desc>
      <defs>
        <pattern id="c6-dots" width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.85" class="dg-dot"/>
        </pattern>
        <marker id="c6-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow"/>
        </marker>
        <marker id="c6-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-accent"/>
        </marker>
      </defs>
      <rect width="660" height="328" class="dg-bg"/>
      <rect width="660" height="328" fill="url(#c6-dots)" opacity="0.55"/>
      <rect x="20" y="20" width="204" height="116" rx="8" class="dg-zone"/>
      <rect x="32" y="24" width="108" height="12" rx="2" class="dg-mask"/>
      <text x="86" y="33" text-anchor="middle" class="dg-tag">CONTAINER A</text>
      <rect x="244" y="20" width="204" height="116" rx="8" class="dg-zone"/>
      <rect x="256" y="24" width="108" height="12" rx="2" class="dg-mask"/>
      <text x="310" y="33" text-anchor="middle" class="dg-tag">CONTAINER B</text>
      <rect x="20" y="168" width="428" height="112" rx="8" class="dg-zone"/>
      <rect x="32" y="172" width="228" height="12" rx="2" class="dg-mask"/>
      <text x="146" y="181" text-anchor="middle" class="dg-tag">SHARED OCI IMAGE · READ-ONLY</text>
      <line x1="122" y1="124" x2="122" y2="168" class="dg-line" marker-end="url(#c6-arrow)"/>
      <line x1="346" y1="124" x2="346" y2="168" class="dg-line" marker-end="url(#c6-arrow)"/>
      <line x1="436" y1="92" x2="496" y2="92" class="dg-line-accent" marker-end="url(#c6-arrow-accent)"/>
      <rect x="448" y="70" width="40" height="14" rx="2" class="dg-mask"/>
      <text x="468" y="80" text-anchor="middle" class="dg-edge-focal">MOUNT</text>
      <text x="122" y="54" text-anchor="middle" class="dg-name">Nginx process A</text>
      <rect x="32" y="64" width="180" height="60" rx="6" class="dg-mask"/>
      <rect x="32" y="64" width="180" height="60" rx="6" class="dg-ghost"/>
      <text x="122" y="88" text-anchor="middle" class="dg-name">Writable upperdir</text>
      <text x="122" y="106" text-anchor="middle" class="dg-sub">ephemeral · lost on rm</text>
      <text x="346" y="54" text-anchor="middle" class="dg-name">Nginx process B</text>
      <rect x="256" y="64" width="180" height="60" rx="6" class="dg-mask"/>
      <rect x="256" y="64" width="180" height="60" rx="6" class="dg-ghost"/>
      <text x="346" y="88" text-anchor="middle" class="dg-name">Writable upperdir</text>
      <text x="346" y="106" text-anchor="middle" class="dg-sub">ephemeral · lost on rm</text>
      <rect x="496" y="44" width="144" height="92" rx="6" class="dg-mask"/>
      <rect x="496" y="44" width="144" height="92" rx="6" class="dg-focal"/>
      <rect x="504" y="52" width="32" height="12" rx="2" class="dg-chip-focal"/>
      <text x="520" y="61" text-anchor="middle" class="dg-tag-focal">VOL</text>
      <text x="568" y="86" text-anchor="middle" class="dg-name-focal">Volume</text>
      <text x="568" y="104" text-anchor="middle" class="dg-sub-focal">/var/lib/data</text>
      <text x="568" y="122" text-anchor="middle" class="dg-sub">survives rm</text>
      <rect x="36" y="192" width="396" height="24" rx="4" class="dg-node"/>
      <text x="48" y="208" class="dg-sub">Layer 3 · nginx.conf &amp; static site</text>
      <rect x="36" y="220" width="396" height="24" rx="4" class="dg-node"/>
      <text x="48" y="236" class="dg-sub">Layer 2 · nginx binary &amp; libraries</text>
      <rect x="36" y="248" width="396" height="24" rx="4" class="dg-node-muted"/>
      <text x="48" y="264" class="dg-sub">Layer 1 · minimal Linux base files</text>
      <line x1="20" y1="296" x2="640" y2="296" class="dg-rule"/>
      <rect x="20" y="308" width="14" height="10" rx="2" class="dg-node"/>
      <text x="40" y="317" class="dg-legend">Immutable image layer</text>
      <rect x="192" y="308" width="14" height="10" rx="2" class="dg-ghost"/>
      <text x="212" y="317" class="dg-legend">Temporary container writes</text>
      <rect x="396" y="308" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="416" y="317" class="dg-legend">Focal: durable volume</text>
    </svg>
  </div>
  <figcaption><strong>Copy-on-write in one glance.</strong> Both containers read the exact same base layers on disk (and even share clean memory pages in the kernel cache). Anything that must outlive a container belongs in a mounted <strong>volume</strong>, never in the scratch layer.</figcaption>
</figure>

---

## What Docker and Podman actually add (and why they differ)

Once you separate **packaging (OCI images)**, **low-level kernel setup (OCI runtimes)**, and **developer workflows (container engines)**, the whole container ecosystem stops looking like competing black boxes:

| Layer in the stack | Examples | Single responsibility |
| --- | --- | --- |
| **Linux kernel** | `namespaces`, `cgroups v2`, `OverlayFS`, `seccomp` | Enforces visibility, resource budgets, and syscall rules on processes. |
| **Low-level OCI runtime** | `runc` (Go), `crun` (C) | Reads an unpacked folder + `config.json`, makes the Linux syscalls, starts the process, and gets out of the way. |
| **Daemon / manager** | `containerd`, `CRI-O`, `dockerd` | Pulls OCI images, unpacks OverlayFS snapshots, supervises container lifecycles, and exposes an API. |
| **User-facing CLI / engine** | **Docker**, **Podman** | Gives humans friendly commands (`build`, `pull`, `run`, `logs`, `compose`) and wires up local networks and volumes. |

Notice what [Docker](https://docs.docker.com/engine/) and [Podman](https://docs.podman.io/en/latest/) have in common first: **both connect the same three places—a CLI client, a container host (storing local images and running containers), and a remote OCI registry**:

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 07 · Full engine architecture</p>
    <p class="diagram-heading">How build, pull, and run move between client, host, and registry</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 348" role="img" aria-labelledby="c7b-engine-arch-title c7b-engine-arch-desc">
      <title id="c7b-engine-arch-title">Full container architecture across client, host, and registry</title>
      <desc id="c7b-engine-arch-desc">Client commands docker build, docker pull, and docker run talk to the Docker daemon on the host, which builds or pulls OCI images from a remote registry into the local image cache and starts isolated containers from those images.</desc>
      <defs>
        <pattern id="c7b-dots" width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.85" class="dg-dot"/>
        </pattern>
        <marker id="c7b-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow"/>
        </marker>
        <marker id="c7b-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-accent"/>
        </marker>
        <marker id="c7b-arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-link"/>
        </marker>
      </defs>
      <rect width="660" height="348" class="dg-bg"/>
      <rect width="660" height="348" fill="url(#c7b-dots)" opacity="0.55"/>
      <rect x="16" y="20" width="144" height="272" rx="8" class="dg-zone"/>
      <rect x="28" y="24" width="60" height="12" rx="2" class="dg-mask"/>
      <text x="58" y="33" text-anchor="middle" class="dg-tag">CLIENT</text>
      <rect x="192" y="20" width="284" height="272" rx="8" class="dg-zone"/>
      <rect x="204" y="24" width="108" height="12" rx="2" class="dg-mask"/>
      <text x="258" y="33" text-anchor="middle" class="dg-tag-focal">CONTAINER HOST</text>
      <rect x="508" y="20" width="136" height="272" rx="8" class="dg-zone"/>
      <rect x="520" y="24" width="80" height="12" rx="2" class="dg-mask"/>
      <text x="560" y="33" text-anchor="middle" class="dg-tag-link">REGISTRY</text>
      <line x1="148" y1="72" x2="208" y2="72" class="dg-line" marker-end="url(#c7b-arrow)"/>
      <path d="M 148,136 H 164 Q 172,136 172,128 V 96 Q 172,88 180,88 H 208" class="dg-line-link" marker-end="url(#c7b-arrow-link)"/>
      <path d="M 148,200 H 176 Q 184,200 184,192 V 112 Q 184,104 192,104 H 208" class="dg-line-accent" marker-end="url(#c7b-arrow-accent)"/>
      <line x1="460" y1="88" x2="520" y2="88" class="dg-line-link" marker-end="url(#c7b-arrow-link)"/>
      <line x1="520" y1="220" x2="460" y2="220" class="dg-line-link" marker-end="url(#c7b-arrow-link)"/>
      <line x1="406" y1="120" x2="406" y2="164" class="dg-line" marker-end="url(#c7b-arrow)"/>
      <line x1="262" y1="120" x2="262" y2="164" class="dg-line-accent" marker-end="url(#c7b-arrow-accent)"/>
      <line x1="352" y1="220" x2="316" y2="220" class="dg-line-dashed" marker-end="url(#c7b-arrow)"/>
      <rect x="468" y="66" width="44" height="14" rx="2" class="dg-mask"/>
      <text x="490" y="76" text-anchor="middle" class="dg-edge-link">QUERY</text>
      <rect x="468" y="198" width="44" height="14" rx="2" class="dg-mask"/>
      <text x="490" y="208" text-anchor="middle" class="dg-edge-link">LAYERS</text>
      <rect x="414" y="136" width="40" height="14" rx="2" class="dg-mask"/>
      <text x="434" y="146" text-anchor="middle" class="dg-edge">STORE</text>
      <rect x="212" y="136" width="42" height="14" rx="2" class="dg-mask"/>
      <text x="233" y="146" text-anchor="middle" class="dg-edge-focal">SPAWN</text>
      <rect x="28" y="52" width="120" height="44" rx="6" class="dg-mask"/>
      <rect x="28" y="52" width="120" height="44" rx="6" class="dg-node"/>
      <text x="88" y="71" text-anchor="middle" class="dg-name">docker build</text>
      <text x="88" y="86" text-anchor="middle" class="dg-sub">from Dockerfile</text>
      <rect x="28" y="116" width="120" height="44" rx="6" class="dg-mask"/>
      <rect x="28" y="116" width="120" height="44" rx="6" class="dg-node"/>
      <text x="88" y="135" text-anchor="middle" class="dg-name">docker pull</text>
      <text x="88" y="150" text-anchor="middle" class="dg-sub">fetch OCI image</text>
      <rect x="28" y="180" width="120" height="44" rx="6" class="dg-mask"/>
      <rect x="28" y="180" width="120" height="44" rx="6" class="dg-focal"/>
      <text x="88" y="199" text-anchor="middle" class="dg-name-focal">docker run</text>
      <text x="88" y="214" text-anchor="middle" class="dg-sub-focal">start process</text>
      <rect x="208" y="56" width="252" height="64" rx="6" class="dg-mask"/>
      <rect x="208" y="56" width="252" height="64" rx="6" class="dg-focal"/>
      <text x="334" y="84" text-anchor="middle" class="dg-name-focal">Docker daemon (dockerd)</text>
      <text x="334" y="102" text-anchor="middle" class="dg-sub-focal">manages images, networks &amp; containers</text>
      <rect x="208" y="164" width="108" height="112" rx="6" class="dg-mask"/>
      <rect x="208" y="164" width="108" height="112" rx="6" class="dg-node"/>
      <text x="262" y="186" text-anchor="middle" class="dg-name">Containers</text>
      <text x="262" y="206" text-anchor="middle" class="dg-sub">web #1 (:80)</text>
      <text x="262" y="226" text-anchor="middle" class="dg-sub">web #2 (:80)</text>
      <text x="262" y="246" text-anchor="middle" class="dg-sub">worker #1</text>
      <text x="262" y="264" text-anchor="middle" class="dg-sub">(live procs)</text>
      <rect x="352" y="164" width="108" height="112" rx="6" class="dg-mask"/>
      <rect x="352" y="164" width="108" height="112" rx="6" class="dg-node"/>
      <text x="406" y="186" text-anchor="middle" class="dg-name">Images</text>
      <text x="406" y="208" text-anchor="middle" class="dg-sub">nginx:alpine</text>
      <text x="406" y="228" text-anchor="middle" class="dg-sub">ubuntu:24.04</text>
      <text x="406" y="248" text-anchor="middle" class="dg-sub">redis:7</text>
      <text x="406" y="264" text-anchor="middle" class="dg-sub">(on-disk cache)</text>
      <rect x="520" y="56" width="112" height="220" rx="6" class="dg-mask"/>
      <rect x="520" y="56" width="112" height="220" rx="6" class="dg-link-box"/>
      <text x="576" y="82" text-anchor="middle" class="dg-name">OCI Registry</text>
      <text x="576" y="100" text-anchor="middle" class="dg-sub">Docker Hub</text>
      <text x="576" y="116" text-anchor="middle" class="dg-sub">GHCR · Quay</text>
      <line x1="532" y1="132" x2="620" y2="132" class="dg-rule"/>
      <text x="576" y="156" text-anchor="middle" class="dg-sub">ubuntu</text>
      <text x="576" y="180" text-anchor="middle" class="dg-sub">nginx</text>
      <text x="576" y="204" text-anchor="middle" class="dg-sub">redis</text>
      <text x="576" y="228" text-anchor="middle" class="dg-sub">postgres</text>
      <line x1="16" y1="308" x2="644" y2="308" class="dg-rule"/>
      <line x1="16" y1="326" x2="40" y2="326" class="dg-line-link" marker-end="url(#c7b-arrow-link)"/>
      <text x="48" y="330" class="dg-legend">Registry pull / query</text>
      <line x1="196" y1="326" x2="220" y2="326" class="dg-line-accent" marker-end="url(#c7b-arrow-accent)"/>
      <text x="228" y="330" class="dg-legend">Focal: run path</text>
      <line x1="344" y1="326" x2="368" y2="326" class="dg-line-dashed" marker-end="url(#c7b-arrow)"/>
      <text x="376" y="330" class="dg-legend">OverlayFS mount from local cache</text>
    </svg>
  </div>
  <figcaption><strong>Three zones, three verbs.</strong> <code>build</code> turns a <code>Dockerfile</code> into cached image layers on the host; <code>pull</code> downloads layers from a remote registry into that cache; <code>run</code> mounts those cached layers and spawns an isolated Linux process.</figcaption>
</figure>

An image you build with `podman build` pushes cleanly to any OCI registry in that right-hand box and runs under `docker run`—or inside Kubernetes—without changing a single byte.

Where Docker and Podman differ is **what sits at the top of that Container Host box**:

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 08 · Daemon vs. daemonless</p>
    <p class="diagram-heading">Docker talks to a background daemon; Podman forks directly</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 332" role="img" aria-labelledby="c7-docker-vs-podman-title c7-docker-vs-podman-desc">
      <title id="c7-docker-vs-podman-title">Docker client-daemon architecture versus Podman daemonless architecture</title>
      <desc id="c7-docker-vs-podman-desc">Docker CLI sends API calls over a socket to dockerd and containerd, whereas Podman forks conmon and an OCI runtime directly without a central daemon; both converge on runc or crun and the Linux kernel.</desc>
      <defs>
        <pattern id="c7-dots" width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.85" class="dg-dot"/>
        </pattern>
        <marker id="c7-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow"/>
        </marker>
        <marker id="c7-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-accent"/>
        </marker>
        <marker id="c7-arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-link"/>
        </marker>
      </defs>
      <rect width="660" height="332" class="dg-bg"/>
      <rect width="660" height="332" fill="url(#c7-dots)" opacity="0.55"/>
      <rect x="20" y="20" width="296" height="184" rx="8" class="dg-zone"/>
      <rect x="32" y="24" width="116" height="12" rx="2" class="dg-mask"/>
      <text x="90" y="33" text-anchor="middle" class="dg-tag">DOCKER · DAEMON</text>
      <rect x="344" y="20" width="296" height="184" rx="8" class="dg-zone"/>
      <rect x="356" y="24" width="144" height="12" rx="2" class="dg-mask"/>
      <text x="428" y="33" text-anchor="middle" class="dg-tag-focal">PODMAN · DAEMONLESS</text>
      <line x1="140" y1="80" x2="188" y2="80" class="dg-line-link" marker-end="url(#c7-arrow-link)"/>
      <line x1="244" y1="108" x2="244" y2="132" class="dg-line" marker-end="url(#c7-arrow)"/>
      <path d="M 244,188 V 208 Q 244,216 252,216 H 272 Q 280,216 280,224 V 236" class="dg-line" marker-end="url(#c7-arrow)"/>
      <line x1="472" y1="80" x2="520" y2="80" class="dg-line-accent" marker-end="url(#c7-arrow-accent)"/>
      <path d="M 572,108 V 208 Q 572,216 564,216 H 388 Q 380,216 380,224 V 236" class="dg-line-accent" marker-end="url(#c7-arrow-accent)"/>
      <rect x="148" y="58" width="32" height="14" rx="2" class="dg-mask"/>
      <text x="164" y="68" text-anchor="middle" class="dg-edge-link">API</text>
      <rect x="478" y="58" width="36" height="14" rx="2" class="dg-mask"/>
      <text x="496" y="68" text-anchor="middle" class="dg-edge-focal">FORK</text>
      <rect x="36" y="52" width="104" height="56" rx="6" class="dg-mask"/>
      <rect x="36" y="52" width="104" height="56" rx="6" class="dg-node"/>
      <text x="88" y="76" text-anchor="middle" class="dg-name">docker CLI</text>
      <text x="88" y="94" text-anchor="middle" class="dg-sub">client only</text>
      <rect x="188" y="52" width="112" height="56" rx="6" class="dg-mask"/>
      <rect x="188" y="52" width="112" height="56" rx="6" class="dg-node"/>
      <text x="244" y="76" text-anchor="middle" class="dg-name">dockerd</text>
      <text x="244" y="94" text-anchor="middle" class="dg-sub">engine daemon</text>
      <rect x="172" y="132" width="144" height="56" rx="6" class="dg-mask"/>
      <rect x="172" y="132" width="144" height="56" rx="6" class="dg-node"/>
      <text x="244" y="156" text-anchor="middle" class="dg-name">containerd</text>
      <text x="244" y="174" text-anchor="middle" class="dg-sub">+ shim supervisor</text>
      <rect x="360" y="52" width="112" height="56" rx="6" class="dg-mask"/>
      <rect x="360" y="52" width="112" height="56" rx="6" class="dg-focal"/>
      <text x="416" y="76" text-anchor="middle" class="dg-name-focal">podman CLI</text>
      <text x="416" y="94" text-anchor="middle" class="dg-sub-focal">no daemon</text>
      <rect x="520" y="52" width="104" height="56" rx="6" class="dg-mask"/>
      <rect x="520" y="52" width="104" height="56" rx="6" class="dg-node"/>
      <text x="572" y="76" text-anchor="middle" class="dg-name">conmon</text>
      <text x="572" y="94" text-anchor="middle" class="dg-sub">tiny monitor</text>
      <text x="456" y="152" text-anchor="middle" class="dg-callout">No central daemon—runs</text>
      <text x="456" y="170" text-anchor="middle" class="dg-callout">under user or systemd.</text>
      <rect x="120" y="236" width="420" height="52" rx="6" class="dg-mask"/>
      <rect x="120" y="236" width="420" height="52" rx="6" class="dg-node"/>
      <text x="330" y="258" text-anchor="middle" class="dg-name">OCI runtime (runc / crun) → Linux kernel</text>
      <text x="330" y="276" text-anchor="middle" class="dg-sub">creates namespaces, cgroups &amp; OverlayFS mount</text>
      <line x1="20" y1="300" x2="640" y2="300" class="dg-rule"/>
      <line x1="20" y1="316" x2="44" y2="316" class="dg-line-link" marker-end="url(#c7-arrow-link)"/>
      <text x="52" y="320" class="dg-legend">Client-server socket</text>
      <line x1="208" y1="316" x2="232" y2="316" class="dg-line-accent" marker-end="url(#c7-arrow-accent)"/>
      <text x="240" y="320" class="dg-legend">Focal: direct fork-exec</text>
    </svg>
  </div>
  <figcaption><strong>Same standard at the bottom, different supervision at the top.</strong> Note that <code>containerd</code> inside Docker's stack is also the standalone container runtime many Kubernetes nodes use directly—without needing <code>dockerd</code>.</figcaption>
</figure>

Two practical takeaways from that architecture:

- **Daemon vs. daemonless:** When you run `docker run`, the `docker` CLI sends an API request over a socket to `dockerd`, which asks `containerd` to launch your container under a tiny per-container `shim` process. When you run `podman run`, Podman forks `conmon` and `crun`/`runc` directly as child processes—making it natural to manage containers as ordinary `systemd` services (for example via Podman Quadlets on servers and edge devices).
- **Rootful vs. rootless:** Historically, `dockerd` ran as host `root`, meaning access to the Docker socket was equivalent to root on the machine. Podman popularized **rootless containers** (using Linux **user namespaces** so an unprivileged user runs containers safely), and Docker Engine supports [rootless mode](https://docs.docker.com/engine/security/rootless/) as well.

---

## How `-p 8080:80` reaches an isolated container

There is one last piece of "container magic" worth making visual before moving to Kubernetes: **port publishing**.

When you start Nginx with `docker run -p 127.0.0.1:8080:80 nginx:stable-alpine` (or the identical `podman run` command), Nginx inside the container still listens on port `80`—yet your browser connects to `127.0.0.1:8080`. How does a packet cross between the host and an isolated network namespace?

Linux provides a **virtual Ethernet (`veth`) pair**: a software patch cable with two ends. Put one end inside the container's network namespace (`eth0`) and plug the other end into a virtual switch (`bridge`) or user-space network stack on the host, then forward host port `8080` to container port `80`:

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 09 · Data flow</p>
    <p class="diagram-heading">How <code>-p 8080:80</code> bridges two network namespaces</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 236" role="img" aria-labelledby="c8-container-netns-title c8-container-netns-desc">
      <title id="c8-container-netns-title">Packet flow from host port 8080 across a veth pair to container port 80</title>
      <desc id="c8-container-netns-desc">A browser connects to 127.0.0.1:8080 in the host network namespace; port forwarding sends traffic through a virtual Ethernet cable across the namespace boundary to eth0 port 80 on Nginx.</desc>
      <defs>
        <pattern id="c8-dots" width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.85" class="dg-dot"/>
        </pattern>
        <marker id="c8-arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-link"/>
        </marker>
        <marker id="c8-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-accent"/>
        </marker>
      </defs>
      <rect width="660" height="236" class="dg-bg"/>
      <rect width="660" height="236" fill="url(#c8-dots)" opacity="0.55"/>
      <rect x="168" y="28" width="212" height="148" rx="8" class="dg-zone"/>
      <rect x="180" y="32" width="108" height="12" rx="2" class="dg-mask"/>
      <text x="234" y="41" text-anchor="middle" class="dg-tag">HOST NETNS</text>
      <rect x="436" y="28" width="204" height="148" rx="8" class="dg-zone"/>
      <rect x="448" y="32" width="132" height="12" rx="2" class="dg-mask"/>
      <text x="514" y="41" text-anchor="middle" class="dg-tag-focal">CONTAINER NETNS</text>
      <line x1="132" y1="108" x2="188" y2="108" class="dg-line-link" marker-end="url(#c8-arrow-link)"/>
      <line x1="360" y1="108" x2="456" y2="108" class="dg-line-accent" marker-end="url(#c8-arrow-accent)"/>
      <rect x="140" y="86" width="40" height="14" rx="2" class="dg-mask"/>
      <text x="160" y="96" text-anchor="middle" class="dg-edge-link">HTTP</text>
      <rect x="378" y="86" width="60" height="14" rx="2" class="dg-mask"/>
      <text x="408" y="96" text-anchor="middle" class="dg-edge-focal">VETH PAIR</text>
      <rect x="20" y="76" width="112" height="64" rx="6" class="dg-mask"/>
      <rect x="20" y="76" width="112" height="64" rx="6" class="dg-node"/>
      <text x="76" y="104" text-anchor="middle" class="dg-name">Browser</text>
      <text x="76" y="122" text-anchor="middle" class="dg-sub">:8080 request</text>
      <rect x="188" y="76" width="172" height="64" rx="6" class="dg-mask"/>
      <rect x="188" y="76" width="172" height="64" rx="6" class="dg-node"/>
      <text x="274" y="104" text-anchor="middle" class="dg-name">Bridge / NAT</text>
      <text x="274" y="122" text-anchor="middle" class="dg-sub">host :8080 → :80</text>
      <rect x="456" y="76" width="168" height="64" rx="6" class="dg-mask"/>
      <rect x="456" y="76" width="168" height="64" rx="6" class="dg-focal"/>
      <text x="540" y="104" text-anchor="middle" class="dg-name-focal">Nginx (:80)</text>
      <text x="540" y="122" text-anchor="middle" class="dg-sub-focal">eth0 · 10.88.0.4</text>
      <line x1="20" y1="196" x2="640" y2="196" class="dg-rule"/>
      <line x1="20" y1="214" x2="44" y2="214" class="dg-line-accent" marker-end="url(#c8-arrow-accent)"/>
      <text x="52" y="218" class="dg-legend">Focal: virtual cable crossing namespace wall</text>
      <text x="640" y="218" text-anchor="end" class="dg-callout">Left of colon is host (:8080); right is container (:80).</text>
    </svg>
  </div>
  <figcaption><strong>Two ends of a virtual wire.</strong> Nginx doesn't need to know port <code>8080</code> exists on the host—it binds port <code>80</code> in its own private network namespace.</figcaption>
</figure>

<details class="article-example">
<summary>Try the exact same OCI image with Docker or Podman</summary>

Pick whichever engine is installed on your machine. Both pull the same OCI image, publish `127.0.0.1:8080` to container port `80`, fetch the welcome page, and clean up:

```sh
# With Docker:
docker run --rm -d --name hello-web -p 127.0.0.1:8080:80 docker.io/library/nginx:stable-alpine
curl http://127.0.0.1:8080
docker stop hello-web
```

```sh
# Or with Podman:
podman run --rm -d --name hello-web -p 127.0.0.1:8080:80 docker.io/library/nginx:stable-alpine
curl http://127.0.0.1:8080
podman stop hello-web
```

</details>

---

## Frequently asked questions

### Can you run a Linux container without Docker or Podman?

Yes. Linux containers are regular Linux processes isolated by kernel namespaces, bounded by control groups (cgroups), and given a separate root directory. You can create one directly with standard Linux utilities like unshare and chroot or pivot_root, or with lightweight tools like systemd-nspawn, runc, or crun.

### Are Linux containers lightweight virtual machines?

No. A virtual machine emulates hardware and boots its own separate guest operating system kernel. A Linux container is one or more ordinary processes running directly on the host's existing Linux kernel, with private views of files, process IDs, and networking.

### Why can an Alpine or Ubuntu container run on Fedora, while macOS and Windows need a VM?

Containers bring their own user-space files (shells, libraries, package managers) and talk to the host's Linux kernel through standard Linux system calls. Any compatible Linux host already has that kernel; macOS and Windows run different kernels, so container tools start a small Linux virtual machine behind the scenes.

### What is the difference between an OCI container image and a running container?

An OCI image is an inert package on disk made of read-only filesystem layers plus a small JSON configuration file. A container is a live Linux process started from that image, with a thin writable scratch layer on top that disappears when the container is removed.

### What is the difference between Docker and Podman?

Both build and run the same standard OCI images and hand container execution to low-level OCI runtimes like runc or crun. Docker's CLI sends requests to a long-running background daemon (dockerd and containerd), whereas Podman is daemonless and forks container processes directly under your user session or systemd.

---

## Where one container ends—and Kubernetes begins

Keep one rule in your pocket: **an image packages files; Linux isolates the running process; Docker and Podman automate the setup on a single machine.**

None of those tools answer what happens when one machine isn't enough. If you want **three copies** of `hello-web` spread across servers, **automatic replacement** on a surviving machine when a server goes dark, **one stable address** for callers while containers come and go, and **zero-downtime updates**, you need an orchestrator. Continue directly to **[Part 2: What Is Kubernetes? From One Container to a Cluster](/writing/kubernetes-from-scratch/)**.
