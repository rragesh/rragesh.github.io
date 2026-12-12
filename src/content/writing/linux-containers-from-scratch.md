---
title: "What Is a Linux Container? Start Without Docker"
seoTitle: Linux Containers Without Docker
description: Learn what Linux containers really are, run an isolated shell without Docker or Podman, and see how both tools turn an image into a running container.
summary: Part 1 of 2. Run an isolated shell with Linux tools, then see what Docker and Podman add.
group: container-fundamentals
author: Ragesh Ramachandran
order: 7
---

A **Linux container** is one or more processes running on a shared Linux kernel with their own view of things like files, other processes, and the network. Linux provides that isolation, so you can run a container without Docker or Podman.

When you start a web server in a container, the web server is still a program doing ordinary things: reading a file, listening on a port, replying to a request. To understand containers, follow what changes around the process. This is part 1 of a two-part series.

## What does a container share with its host?

A **program** is code you can run. A **process** is a running instance of it. Open two shells and you have two processes, even if both came from the same program. The **kernel** is the part of Linux that gives those processes time on the CPU and handles requests to open files, allocate memory, and use the network.

Two containers on the same Linux host normally share that host's kernel. Each can have a different set of tools and libraries. An Alpine container can run on an Ubuntu host because it brings its own files and still asks the host's Linux kernel to do the work. A virtual machine, by comparison, boots a separate guest kernel. On macOS or Windows, tools typically run Linux containers inside a Linux VM; inside that VM the containers still share a kernel.

<figure class="concept-diagram">
  <div class="diagram-canvas">
    <svg viewBox="0 0 320 188" role="img" aria-labelledby="shared-kernel-title shared-kernel-desc">
      <title id="shared-kernel-title">Two containers, one Linux kernel</title>
      <desc id="shared-kernel-desc">A web server and a worker have separate application files and libraries, but both use the same host kernel.</desc>
      <defs><marker id="shared-kernel-arrow" markerWidth="6" markerHeight="6" refX="8" refY="4" viewBox="0 0 8 8" orient="auto"><path class="diagram-arrowhead" d="M0 0L8 4L0 8Z"/></marker></defs>
      <text x="16" y="24" class="diagram-tag">LINUX HOST</text>
      <g class="diagram-line" marker-end="url(#shared-kernel-arrow)">
        <path d="M84 100V124"/>
        <path d="M236 100V124"/>
      </g>
      <rect x="16" y="36" width="136" height="64" rx="6" class="diagram-node"/>
      <rect x="168" y="36" width="136" height="64" rx="6" class="diagram-node"/>
      <text x="28" y="62">Web server</text>
      <text x="28" y="82" class="diagram-note">Nginx container</text>
      <text x="180" y="62">Worker process</text>
      <text x="180" y="82" class="diagram-note">Python container</text>
      <rect x="16" y="124" width="288" height="48" rx="6" class="diagram-focus"/>
      <text x="28" y="145">Shared Linux kernel</text>
      <text x="28" y="161" class="diagram-note">CPU time · memory · files · networking</text>
    </svg>
  </div>
  <figcaption><strong>Separate files, shared kernel.</strong> Both programs ask the same kernel to do things like read files or send network packets.</figcaption>
</figure>

This distinction explains a problem that shows up on robots: shipping new libraries in a container doesn't replace the kernel driver on the host. A GPU program still needs a compatible host driver. [The Jetson Orin guide](/writing/jetson-orin-docker-base-image/) shows what that looks like when picking a real base image.

## What makes the process feel separate?

### Namespaces: what can I see?

A [namespace](https://man7.org/linux/man-pages/man7/namespaces.7.html) gives a process its own view of one part of the system. In a **PID namespace**, for example, your shell can be process `1` to itself while the host sees it under a different process ID. The host can see into the container's process namespace; the container doesn't get the host's whole process list.

<figure class="concept-diagram">
  <div class="diagram-canvas">
    <svg viewBox="0 0 320 172" role="img" aria-labelledby="pid-views-title pid-views-desc">
      <title id="pid-views-title">The same process has two PIDs</title>
      <desc id="pid-views-desc">The host sees the container shell as PID 4270 alongside other processes; the new namespace sees that same shell as PID 1 and cannot see the host's other processes.</desc>
      <rect x="16" y="16" width="136" height="140" rx="6" class="diagram-panel"/>
      <rect x="168" y="16" width="136" height="140" rx="6" class="diagram-panel"/>
      <text x="28" y="38" class="diagram-tag">HOST VIEW</text>
      <text x="180" y="38" class="diagram-tag">INSIDE VIEW</text>
      <text x="28" y="66" class="diagram-mono">1</text>
      <text x="68" y="66" class="diagram-mono">init</text>
      <text x="28" y="90" class="diagram-mono">2038</text>
      <text x="68" y="90" class="diagram-mono">terminal</text>
      <rect x="24" y="104" width="120" height="32" rx="4" class="diagram-focus"/>
      <rect x="176" y="104" width="120" height="32" rx="4" class="diagram-focus"/>
      <text x="28" y="124" class="diagram-mono">4270</text>
      <text x="68" y="124" class="diagram-mono">shell</text>
      <text x="180" y="124" class="diagram-mono">1</text>
      <text x="220" y="124" class="diagram-mono">shell</text>
      <text x="180" y="67" class="diagram-note">Host processes</text>
      <text x="180" y="84" class="diagram-note">aren't in view.</text>
    </svg>
  </div>
  <figcaption><strong>One shell, two process IDs.</strong> PID 4270 is an example. Inside the new namespace, the same shell sees itself as PID 1.</figcaption>
</figure>

A mount namespace lets processes have their own view of which filesystems are mounted. With a separate **root filesystem**, `/` can start at a different directory tree. A network namespace can give a container its own interfaces and port numbers. That's how two containers with separate network namespaces can both listen on port `80` without fighting over it. A container tool can also deliberately share some of these views with the host.

<figure class="concept-diagram">
  <div class="diagram-canvas">
    <svg viewBox="0 0 320 164" role="img" aria-labelledby="root-views-title root-views-desc">
      <title id="root-views-title">One path, different filesystems</title>
      <desc id="root-views-desc">Reading /etc/os-release on an Ubuntu host returns the Ubuntu file, while reading that path in a Debian container returns the Debian file.</desc>
      <defs><marker id="root-views-arrow" markerWidth="6" markerHeight="6" refX="8" refY="4" viewBox="0 0 8 8" orient="auto"><path class="diagram-arrowhead" d="M0 0L8 4L0 8Z"/></marker></defs>
      <text x="160" y="24" class="diagram-mono" text-anchor="middle">Open /etc/os-release</text>
      <g class="diagram-line" marker-end="url(#root-views-arrow)">
        <path d="M132 36H92Q84 36 84 44V64"/>
        <path d="M188 36H228Q236 36 236 44V64"/>
      </g>
      <rect x="16" y="64" width="136" height="84" rx="6" class="diagram-node"/>
      <rect x="168" y="64" width="136" height="84" rx="6" class="diagram-focus"/>
      <text x="28" y="86" class="diagram-tag">HOST ROOT</text>
      <text x="180" y="86" class="diagram-tag">CONTAINER ROOT</text>
      <text x="28" y="113">Ubuntu</text>
      <text x="180" y="113">Debian</text>
      <text x="28" y="132" class="diagram-note">Host's file</text>
      <text x="180" y="132" class="diagram-note">Container's file</text>
    </svg>
  </div>
  <figcaption><strong>Same path, different files.</strong> When the starting point for <code>/</code> changes, a program can open the same path and read a different file.</figcaption>
</figure>

### Control groups: how much can I use?

Linux [control groups (cgroups)](https://docs.kernel.org/admin-guide/cgroup-v2.html) account for and control resources for a group of processes. You can set a memory limit or constrain how much CPU time the group gets. A separate process list doesn't create a resource budget, and a memory limit doesn't hide the host's processes. Those are different jobs.

<figure class="concept-diagram">
  <div class="diagram-canvas">
    <svg viewBox="0 0 320 124" role="img" aria-labelledby="memory-limit-title memory-limit-desc">
      <title id="memory-limit-title">A memory budget for a group of processes</title>
      <desc id="memory-limit-desc">An example control group uses 160 MiB out of a 256 MiB memory limit, leaving 96 MiB under the limit.</desc>
      <text x="16" y="26" class="diagram-tag">CONTAINER MEMORY</text>
      <rect x="16" y="44" width="288" height="32" rx="4" class="diagram-node"/>
      <rect x="16" y="44" width="180" height="32" rx="4" class="diagram-focus"/>
      <text x="28" y="65">160 MiB in use</text>
      <path d="M303 81V91" class="diagram-line"/>
      <text x="304" y="108" class="diagram-note" text-anchor="end">256 MiB limit</text>
    </svg>
  </div>
  <figcaption><strong>A budget, not a separate view.</strong> The kernel accounts for memory used by the group and enforces the limit you've configured.</figcaption>
</figure>

## Can you run a container without Docker or Podman?

Yes. A small experiment makes the process boundary visible. In a disposable Linux VM with `sudo`, [`unshare`](https://man7.org/linux/man-pages/man1/unshare.1.html), and `ps`, start a shell in a new PID namespace:

```sh
sudo unshare --pid --fork --mount-proc /bin/sh
```

Type `echo "$$"` in the new shell and you'll see `1`. Run `ps -o pid,ppid,comm` and you'll typically see just the shell and `ps`. The shell is PID 1 because it is the first process in the new namespace, not because a new operating system booted. `--mount-proc` gives `ps` a fresh view of `/proc` so it reports the inner process list. Type `exit` to go back.

<figure class="concept-diagram">
  <div class="diagram-canvas">
    <svg viewBox="0 0 320 144" role="img" aria-labelledby="unshare-steps-title unshare-steps-desc">
      <title id="unshare-steps-title">What the unshare command changes</title>
      <desc id="unshare-steps-desc">The host shell starts unshare, which creates a PID namespace and mounts a fresh proc filesystem; the new shell runs as PID 1 inside it.</desc>
      <rect x="16" y="46" width="288" height="12" rx="4" class="diagram-panel"/>
      <circle cx="64" cy="52" r="16" class="diagram-node"/>
      <circle cx="160" cy="52" r="16" class="diagram-focus"/>
      <circle cx="256" cy="52" r="16" class="diagram-node"/>
      <g text-anchor="middle">
        <text x="64" y="57" class="diagram-tag">01</text>
        <text x="160" y="57" class="diagram-tag">02</text>
        <text x="256" y="57" class="diagram-tag">03</text>
        <text x="64" y="94">Host shell</text>
        <text x="160" y="94">Linux setup</text>
        <text x="256" y="94">New shell</text>
        <text x="64" y="114" class="diagram-note">Runs unshare</text>
        <text x="160" y="114" class="diagram-note">PID namespace</text>
        <text x="160" y="130" class="diagram-note">and fresh /proc</text>
        <text x="256" y="114" class="diagram-note">Sees itself as 1</text>
      </g>
    </svg>
  </div>
  <figcaption><strong>Linux does the isolation.</strong> <code>unshare</code> requests the setup, and the new shell uses it.</figcaption>
</figure>

That shell still shares the VM's files and network. A container tool such as [`systemd-nspawn`](https://www.freedesktop.org/software/systemd/man/latest/systemd-nspawn.html) can give it a different `/` and a separate network too. It can start from a directory of Linux userspace files, without downloading a container image or running an engine daemon.

<details class="article-example">
<summary>Optional experiment: a container with its own filesystem and network</summary>

On a disposable Debian or Ubuntu VM with `debootstrap`, `systemd-container` and CA certificates installed:

```sh
rootfs=$(mktemp -d "$HOME/container-rootfs.XXXXXX")
sudo debootstrap --variant=minbase stable "$rootfs" https://deb.debian.org/debian
sudo systemd-nspawn --directory="$rootfs" --private-network /bin/sh
```

Inside, `cat /etc/os-release` identifies the downloaded Debian filesystem, and `uname -r` shows the same kernel release as outside. The private network has only a loopback interface. Type `exit` to return to the VM. The downloaded files live in `$rootfs` until you discard the VM.

</details>

## What's the difference between an image and a container?

Starting from a directory works. What if you want a teammate to start with the same web server and the same libraries?

An **image** packages those files and defaults such as which command to start. A **registry** is a server that stores images for others to download. An image on disk isn't running. When a container engine starts a web server from it, the server's process runs with its own view of the filesystem. By default, it can write to a private writable layer above the unchanged image. You can start two containers from one image without one container's local edits changing the other.

<figure class="concept-diagram">
  <div class="diagram-canvas">
    <svg viewBox="0 0 320 196" role="img" aria-labelledby="image-layers-title image-layers-desc">
      <title id="image-layers-title">Two running containers use the same image</title>
      <desc id="image-layers-desc">The two Nginx containers each have a running process and a private writable layer over the same unchanged Nginx image.</desc>
      <rect x="16" y="16" width="136" height="104" rx="6" class="diagram-panel"/>
      <rect x="168" y="16" width="136" height="104" rx="6" class="diagram-panel"/>
      <text x="28" y="39">Container A</text>
      <text x="180" y="39">Container B</text>
      <text x="28" y="57" class="diagram-note">Nginx process</text>
      <text x="180" y="57" class="diagram-note">Nginx process</text>
      <rect x="24" y="72" width="120" height="36" rx="4" class="diagram-node"/>
      <rect x="176" y="72" width="120" height="36" rx="4" class="diagram-node"/>
      <text x="36" y="94" class="diagram-note">Private writes</text>
      <text x="188" y="94" class="diagram-note">Private writes</text>
      <path d="M84 120V136M236 120V136" class="diagram-line"/>
      <rect x="16" y="136" width="288" height="44" rx="6" class="diagram-focus"/>
      <text x="28" y="155">One Nginx image</text>
      <text x="28" y="171" class="diagram-note">Read-only starting files for both</text>
    </svg>
  </div>
  <figcaption><strong>Start from the same files, write separately.</strong> Changing a file in container A's writable layer doesn't edit the image or container B.</figcaption>
</figure>

If you delete a container, you lose that writable layer. For data that must outlive a container, attach a **volume** (storage with its own lifecycle) or deliberately mount a host directory.

## Docker vs. Podman: what do they add?

Docker and Podman offer commands to build an image, pull one from a registry, start a container, connect its network, and inspect what happened. They generally work with the same [OCI image format](https://opencontainers.org/about/overview/), a shared specification for packaging container images. A lower-level **runtime** sets up and starts the actual isolated process using Linux features.

<figure class="concept-diagram">
  <div class="diagram-canvas">
    <svg viewBox="0 0 320 204" role="img" aria-labelledby="container-tools-title container-tools-desc">
      <title id="container-tools-title">Different routes to a Linux container</title>
      <desc id="container-tools-desc">Docker and Podman can use images, while systemd-nspawn can start from a filesystem directory; all three rely on Linux to run an isolated process.</desc>
      <defs><marker id="container-tools-arrow" markerWidth="6" markerHeight="6" refX="8" refY="4" viewBox="0 0 8 8" orient="auto"><path class="diagram-arrowhead" d="M0 0L8 4L0 8Z"/></marker></defs>
      <g class="diagram-line" marker-end="url(#container-tools-arrow)">
        <path d="M82 92V108Q82 116 90 116H104Q112 116 112 124V136"/>
        <path d="M238 92V108Q238 116 230 116H216Q208 116 208 124V136"/>
      </g>
      <rect x="16" y="16" width="132" height="76" rx="6" class="diagram-node"/>
      <rect x="172" y="16" width="132" height="76" rx="6" class="diagram-node"/>
      <text x="28" y="39" class="diagram-tag">IMAGE</text>
      <text x="28" y="66">Docker, Podman</text>
      <text x="184" y="39" class="diagram-tag">DIRECTORY</text>
      <text x="184" y="66">systemd-nspawn</text>
      <rect x="16" y="136" width="288" height="52" rx="6" class="diagram-focus"/>
      <text x="28" y="158">An isolated process on Linux</text>
      <text x="28" y="176" class="diagram-note">Linux provides the isolation.</text>
    </svg>
  </div>
  <figcaption><strong>Different starting points, same underlying idea.</strong> Docker and Podman can start from an image; the nspawn example starts from a directory.</figcaption>
</figure>

The everyday difference is who receives the command. The Docker CLI normally asks [Docker Engine](https://docs.docker.com/engine/), a service running in the background. [Podman](https://docs.podman.io/en/latest/) can run containers from the CLI without a central daemon. **Rootless** is a separate distinction: it means using the engine and running containers without needing host root, and both tools support it.

For Nginx, either tool can read the same image, start the web server, and connect a host port to the container's port `80`. If you map host port `8080` to container port `80`, your browser uses `8080` and Nginx still listens on `80`. The tool wires the two together.

## Where the container ends

An image answers **“What files and command should we start with?”** A container answers **“What can this running process see and use?”** Neither decides how many copies of your program should exist across a set of machines, or where clients should go when one copy is replaced. That's where [part 2, how Kubernetes works](/writing/kubernetes-from-scratch/), picks up.
