---
title: "What Is Kubernetes? From One Container to a Cluster"
seoTitle: "What Is Kubernetes? Control Plane, Nodes & Pods Explained"
description: "Learn how Kubernetes works from first principles: visual guides to the control loop, Pods, Deployments, Services, Gateways, and rolling updates in a cluster."
summary: "Part 2 of 2. Meet the control plane and worker node components, reconciliation loops, Pods, Deployments, Services, and rolling updates—illustrated step by step."
group: container-fundamentals
author: Ragesh Ramachandran
order: 2
faq:
  - question: Does Kubernetes replace Docker or Podman?
    answer: "No. Docker and Podman build OCI images and run containers on a single machine. Kubernetes coordinates a cluster of machines, deciding which node runs each Pod and calling a low-level container runtime such as containerd or CRI-O on each worker node to start the actual Linux containers."
  - question: What are the Kubernetes control plane and worker node components?
    answer: "The control plane holds kube-apiserver (the cluster front door), etcd (the state database), kube-scheduler (which picks a node for each Pod), kube-controller-manager (which runs reconciliation loops), and optionally cloud-controller-manager. Every worker node runs kubelet (the node agent), a container runtime (containerd or CRI-O), and kube-proxy with a CNI network plugin."
  - question: Why does Kubernetes schedule Pods instead of individual containers?
    answer: "A Pod is a thin wrapper that gives one or more tightly coupled containers a shared Linux network namespace (one IP address and localhost) and optional shared storage volumes, while keeping each container’s filesystem separate. Most Pods run a single container, with an optional helper sidecar when needed."
  - question: What is the difference between a Deployment and a Service in Kubernetes?
    answer: "A Deployment manages desired replica count and rolling version updates through ReplicaSets, replacing missing Pods when nodes fail. A Service provides one stable virtual IP and DNS name, routing traffic only to Pods that match its label selector and pass their readiness checks."
  - question: When do you actually need Kubernetes—and when is it overkill?
    answer: "Kubernetes shines when you run stateless or distributed services across multiple machines and need automated placement, cross-node failover, service discovery, and rolling releases. For a single server or a single onboard robot computer tied to local sensors, systemd with Docker Compose or Podman is far simpler to operate."
---

In [Part 1: What Is a Linux Container? Start Without Docker](/writing/linux-containers-from-scratch/), we stripped away the mystery around one container: it is simply an ordinary Linux process given private views (`namespaces`), resource limits (`cgroups`), and layered image files (`OverlayFS`).

Running one Nginx web server on one Linux machine is straightforward. You start the container, publish port `8080`, and let `systemd` restart the process if it crashes.

Then your system grows past one machine—and **four operational problems** land in your lap at once:

1. **Placement:** You now have five servers. Which one has enough free RAM and CPU for the next copy right now?
2. **Machine failure:** `systemd` on Server A can restart a crashed process, *unless Server A itself loses power*. Who notices Server A died and starts a replacement copy on Server C?
3. **Moving IP addresses:** Every replacement container gets a brand-new IP address. How do callers reach your web server without chasing changing IPs?
4. **Safe rollouts:** How do you replace version `v1` with `v2` gradually—checking that each new copy actually answers requests before turning off an old one?

**Kubernetes** exists to solve those exact four problems. You hand Kubernetes a written description of the **desired state** (*"keep three healthy copies of `hello-web` running and reachable at one stable name"*), and a cluster of machines works continuously to keep reality matching what you asked for.

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 01 · Architecture comparison</p>
    <p class="diagram-heading">From babysitting one host to declaring state across a cluster</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 284" role="img" aria-labelledby="k1-single-vs-cluster-title k1-single-vs-cluster-desc">
      <title id="k1-single-vs-cluster-title">Single Linux host versus a Kubernetes cluster</title>
      <desc id="k1-single-vs-cluster-desc">On a single host, one container is tied to one machine and stops if that host fails; in a Kubernetes cluster, a declarative target of three replicas places Pods across multiple worker nodes.</desc>
      <defs>
        <pattern id="k1-dots" width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.85" class="dg-dot"/>
        </pattern>
        <marker id="k1-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-accent"/>
        </marker>
      </defs>
      <rect width="660" height="284" class="dg-bg"/>
      <rect width="660" height="284" fill="url(#k1-dots)" opacity="0.55"/>
      <rect x="20" y="20" width="276" height="212" rx="8" class="dg-zone"/>
      <rect x="32" y="24" width="160" height="12" rx="2" class="dg-mask"/>
      <text x="112" y="33" text-anchor="middle" class="dg-tag">ONE HOST · IMPERATIVE</text>
      <rect x="324" y="20" width="316" height="212" rx="8" class="dg-zone"/>
      <rect x="336" y="24" width="176" height="12" rx="2" class="dg-mask"/>
      <text x="424" y="33" text-anchor="middle" class="dg-tag-focal">KUBERNETES · DECLARATIVE</text>
      <path d="M 436,100 V 112 Q 436,120 428,120 H 390 Q 382,120 382,128 V 136" class="dg-line-accent" marker-end="url(#k1-arrow-accent)"/>
      <line x1="482" y1="100" x2="482" y2="136" class="dg-line-accent" marker-end="url(#k1-arrow-accent)"/>
      <path d="M 528,100 V 112 Q 528,120 536,120 H 574 Q 582,120 582,128 V 136" class="dg-line-accent" marker-end="url(#k1-arrow-accent)"/>
      <rect x="40" y="56" width="236" height="156" rx="6" class="dg-mask"/>
      <rect x="40" y="56" width="236" height="156" rx="6" class="dg-node"/>
      <text x="158" y="82" text-anchor="middle" class="dg-name">Server A (fixed IP)</text>
      <rect x="64" y="96" width="188" height="56" rx="4" class="dg-node-muted"/>
      <text x="158" y="120" text-anchor="middle" class="dg-name">hello-web (:8080)</text>
      <text x="158" y="138" text-anchor="middle" class="dg-sub">1 copy · manual placement</text>
      <text x="158" y="180" text-anchor="middle" class="dg-sub">If Server A dies, app is down</text>
      <rect x="344" y="52" width="276" height="48" rx="6" class="dg-mask"/>
      <rect x="344" y="52" width="276" height="48" rx="6" class="dg-focal"/>
      <text x="482" y="73" text-anchor="middle" class="dg-name-focal">Desired state: 3 ready copies</text>
      <text x="482" y="90" text-anchor="middle" class="dg-sub-focal">auto-placed · stable Service name</text>
      <rect x="340" y="136" width="84" height="76" rx="6" class="dg-mask"/>
      <rect x="340" y="136" width="84" height="76" rx="6" class="dg-node"/>
      <text x="382" y="158" text-anchor="middle" class="dg-tag">NODE 1</text>
      <text x="382" y="184" text-anchor="middle" class="dg-name">Pod A</text>
      <rect x="440" y="136" width="84" height="76" rx="6" class="dg-mask"/>
      <rect x="440" y="136" width="84" height="76" rx="6" class="dg-node"/>
      <text x="482" y="158" text-anchor="middle" class="dg-tag">NODE 2</text>
      <text x="482" y="184" text-anchor="middle" class="dg-name">Pod B</text>
      <rect x="540" y="136" width="84" height="76" rx="6" class="dg-mask"/>
      <rect x="540" y="136" width="84" height="76" rx="6" class="dg-node"/>
      <text x="582" y="158" text-anchor="middle" class="dg-tag">NODE 3</text>
      <text x="582" y="184" text-anchor="middle" class="dg-name">Pod C</text>
      <line x1="20" y1="248" x2="640" y2="248" class="dg-rule"/>
      <rect x="20" y="260" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="40" y="269" class="dg-legend">Focal: cluster-wide target state</text>
      <text x="640" y="269" text-anchor="end" class="dg-callout">You state the outcome; the cluster chooses the machines.</text>
    </svg>
  </div>
  <figcaption><strong>One vocabulary shift explains the whole platform.</strong> Instead of telling a specific server <em>"run this command right now,"</em> you tell the cluster <em>"here is what should stay true."</em></figcaption>
</figure>

**In this guide:**
- [One map of Kubernetes nouns before we dive in](#one-map-of-kubernetes-nouns-before-we-dive-in)
- [The core idea: desired state and the reconciliation loop](#the-core-idea-desired-state-and-the-reconciliation-loop)
- [Inside the Control Plane: the five components that decide](#inside-the-control-plane-the-five-components-that-decide)
- [Inside a Worker Node: the components that run containers](#inside-a-worker-node-the-components-that-run-containers)
- [Step by step: what happens after `kubectl apply`?](#step-by-step-what-happens-after-kubectl-apply)
- [What is a Pod (in Linux terms from Part 1)?](#what-is-a-pod-in-linux-terms-from-part-1)
- [Deployments, ReplicaSets, and cross-node self-healing](#deployments-replicasets-and-cross-node-self-healing)
- [Services and Gateways: stable addresses inside and outside](#services-and-gateways-stable-addresses-inside-and-outside)
- [Zero-downtime rollouts and instant rollbacks](#zero-downtime-rollouts-and-instant-rollbacks)
- [Config, state, and knowing when NOT to use Kubernetes](#config-state-and-knowing-when-not-to-use-kubernetes)
- [Frequently asked questions](#frequently-asked-questions)

---

## One map of Kubernetes nouns before we dive in

Kubernetes documentation can feel overwhelming because it throws twenty nouns at you before explaining which problem each one solves. Keep this six-row table handy—every object corresponds to one concrete job:

| Real-world question | Kubernetes object | Plain-English role |
| --- | --- | --- |
| *What is the smallest unit placed on a machine?* | **Pod** | Wraps one container (plus optional tight helpers) with one shared IP address. |
| *Who keeps N copies alive and updates versions?* | **Deployment** (via **ReplicaSet**) | Watches actual Pod count, replaces lost Pods, and rolls out new image versions safely. |
| *How do internal callers find Pods whose IPs change?* | **Service** | Gives a stable virtual IP and DNS name that routes only to healthy matching Pods. |
| *How does outside internet traffic enter the cluster?* | **Gateway / Ingress / LoadBalancer** | Accepts public HTTP/TLS traffic at the cluster edge and forwards it to internal Services. |
| *Where do settings and credentials live outside the image?* | **ConfigMap & Secret** | Injects environment variables or config files at runtime so one image works in dev and prod. |
| *How does database or file state survive Pod replacement?* | **PersistentVolumeClaim (`PVC`)** | Attaches durable storage with a lifecycle independent of any single Pod. |

---

## The core idea: desired state and the reconciliation loop

Think of a household thermostat. You don't wire a button directly to your furnace burner and tap it every ten minutes. You set a **desired temperature (`21 °C`)**. The thermostat continuously reads the **observed room temperature (`19 °C`)**, sees a gap, turns the heat on, and keeps checking forever.

Every controller in Kubernetes is a thermostat loop built around the cluster's central record:

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 02 · Feedback loop</p>
    <p class="diagram-heading">The Kubernetes reconciliation loop</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 468" role="img" aria-labelledby="k2-reconcile-loop-title k2-reconcile-loop-desc">
      <title id="k2-reconcile-loop-title">Kubernetes continuous reconciliation loop</title>
      <desc id="k2-reconcile-loop-desc">Six clockwise stations—Declare, Observe, focal Compare, Schedule, Act, and Verify—continuously read and write desired and actual state through the central API Server and etcd hub.</desc>
      <defs>
        <pattern id="k2-dots" width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.85" class="dg-dot"/>
        </pattern>
        <marker id="k2-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow"/>
        </marker>
      </defs>
      <rect width="660" height="468" class="dg-bg"/>
      <rect width="660" height="468" fill="url(#k2-dots)" opacity="0.55"/>
      <path d="M 396.000 68.668 A 168 168 0 0 1 456.417 111.108" class="dg-line" marker-end="url(#k2-arrow)"/>
      <path d="M 488.920 164.000 A 168 168 0 0 1 490.788 278.867" class="dg-line" marker-end="url(#k2-arrow)"/>
      <path d="M 460.686 332.000 A 168 168 0 0 1 397.108 378.871" class="dg-line" marker-end="url(#k2-arrow)"/>
      <path d="M 272.000 380.920 A 168 168 0 0 1 204.089 332.916" class="dg-line" marker-end="url(#k2-arrow)"/>
      <path d="M 173.608 280.000 A 168 168 0 0 1 174.655 165.122" class="dg-line" marker-end="url(#k2-arrow)"/>
      <path d="M 206.780 112.000 A 168 168 0 0 1 270.881 67.512" class="dg-line" marker-end="url(#k2-arrow)"/>
      <path d="M 333.7 84.0 L 332.5 186.0" class="spoke" marker-end="url(#k2-arrow)"/>
      <path d="M 433.9 164.0 L 391.5 189.0" class="spoke" marker-end="url(#k2-arrow)"/>
      <path d="M 431.7 280.0 L 394.2 258.9" class="spoke" marker-end="url(#k2-arrow)"/>
      <path d="M 333.7 368.0 L 332.4 262.0" class="spoke" marker-end="url(#k2-arrow)"/>
      <path d="M 232.3 280.0 L 269.8 258.9" class="spoke" marker-end="url(#k2-arrow)"/>
      <path d="M 230.1 164.0 L 272.5 189.0" class="spoke" marker-end="url(#k2-arrow)"/>
      <rect x="344" y="128" width="40" height="14" rx="2" class="dg-mask"/>
      <text x="364" y="138" text-anchor="middle" class="dg-edge">SPEC</text>
      <rect x="276" y="304" width="48" height="14" rx="2" class="dg-mask"/>
      <text x="300" y="314" text-anchor="middle" class="dg-edge">STATUS</text>
      <rect x="272" y="32" width="124" height="52" rx="6" class="dg-mask"/>
      <rect x="272" y="32" width="124" height="52" rx="6" class="dg-node"/>
      <text x="334" y="55" text-anchor="middle" class="dg-name">Declare</text>
      <text x="334" y="72" text-anchor="middle" class="dg-sub">want 3 Pods</text>
      <rect x="416" y="112" width="124" height="52" rx="6" class="dg-mask"/>
      <rect x="416" y="112" width="124" height="52" rx="6" class="dg-node"/>
      <text x="478" y="135" text-anchor="middle" class="dg-name">Observe</text>
      <text x="478" y="152" text-anchor="middle" class="dg-sub">2 Pods running</text>
      <rect x="416" y="280" width="124" height="52" rx="6" class="dg-mask"/>
      <rect x="416" y="280" width="124" height="52" rx="6" class="dg-focal"/>
      <text x="478" y="303" text-anchor="middle" class="dg-name-focal">Compare</text>
      <text x="478" y="320" text-anchor="middle" class="dg-sub-focal">1 Pod missing</text>
      <rect x="272" y="368" width="124" height="52" rx="6" class="dg-mask"/>
      <rect x="272" y="368" width="124" height="52" rx="6" class="dg-node"/>
      <text x="334" y="391" text-anchor="middle" class="dg-name">Schedule</text>
      <text x="334" y="408" text-anchor="middle" class="dg-sub">pick healthy node</text>
      <rect x="124" y="280" width="124" height="52" rx="6" class="dg-mask"/>
      <rect x="124" y="280" width="124" height="52" rx="6" class="dg-node"/>
      <text x="186" y="303" text-anchor="middle" class="dg-name">Act</text>
      <text x="186" y="320" text-anchor="middle" class="dg-sub">start container</text>
      <rect x="124" y="112" width="124" height="52" rx="6" class="dg-mask"/>
      <rect x="124" y="112" width="124" height="52" rx="6" class="dg-node"/>
      <text x="186" y="135" text-anchor="middle" class="dg-name">Verify</text>
      <text x="186" y="152" text-anchor="middle" class="dg-sub">readiness OK</text>
      <rect x="260" y="192" width="144" height="64" rx="8" class="dg-hub"/>
      <text x="332" y="220" text-anchor="middle" class="dg-hub-name">Cluster state</text>
      <text x="332" y="238" text-anchor="middle" class="dg-hub-sub">API Server · etcd</text>
      <line x1="20" y1="436" x2="640" y2="436" class="dg-rule"/>
      <rect x="20" y="446" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="40" y="455" class="dg-legend">Focal: drift check</text>
      <line x1="168" y1="451" x2="192" y2="451" class="spoke" marker-end="url(#k2-arrow)"/>
      <text x="200" y="455" class="dg-legend">State read / write-back</text>
      <text x="640" y="455" text-anchor="end" class="dg-callout">The loop runs continuously.</text>
    </svg>
  </div>
  <figcaption><strong>Level-triggered, not one-shot.</strong> Even if a network hiccup causes a missed event, the next pass compares <code>spec</code> (what you asked for) against <code>status</code> (what is actually running) and closes the gap.</figcaption>
</figure>

---

## Inside the Control Plane: the five components that decide

A Kubernetes **cluster** splits responsibilities cleanly between two kinds of machines: the **Control Plane** (the brain that stores the plan and makes scheduling/healing decisions) and **Worker Nodes** (the Linux machines that actually run your application containers). In a small local lab like `kind` or `k3s`, both roles can live on one machine; in production, the control plane runs across multiple hosts for high availability.

Let's open the hood of the **[Control Plane](https://kubernetes.io/docs/concepts/architecture/#control-plane-components)** first. Notice one architectural rule before anything else: **`kube-apiserver` sits at the center, and nothing else ever touches the database (`etcd`) directly.**

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 03 · Control plane architecture</p>
    <p class="diagram-heading">Every decision flows through kube-apiserver</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 356" role="img" aria-labelledby="k3-control-plane-title k3-control-plane-desc">
      <title id="k3-control-plane-title">Kubernetes control plane components</title>
      <desc id="k3-control-plane-desc">Inside the control plane, focal kube-apiserver is the sole component reading and writing etcd, while kubectl, kube-scheduler, kube-controller-manager, optional cloud-controller-manager, and worker nodes all communicate exclusively with kube-apiserver.</desc>
      <defs>
        <pattern id="k3-dots" width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.85" class="dg-dot"/>
        </pattern>
        <marker id="k3-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow"/>
        </marker>
        <marker id="k3-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-accent"/>
        </marker>
        <marker id="k3-arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-link"/>
        </marker>
      </defs>
      <rect width="660" height="356" class="dg-bg"/>
      <rect width="660" height="356" fill="url(#k3-dots)" opacity="0.55"/>
      <rect x="20" y="20" width="620" height="280" rx="8" class="dg-zone"/>
      <rect x="32" y="24" width="212" height="12" rx="2" class="dg-mask"/>
      <text x="138" y="33" text-anchor="middle" class="dg-tag-focal">CONTROL PLANE · CLUSTER BRAIN</text>
      <path d="M 156,68 H 288 Q 296,68 296,76 V 120" class="dg-line-link" marker-end="url(#k3-arrow-link)"/>
      <path d="M 484,68 H 372 Q 364,68 364,76 V 120" class="dg-line" marker-end="url(#k3-arrow)"/>
      <line x1="228" y1="154" x2="156" y2="154" class="dg-line-accent" marker-end="url(#k3-arrow-accent)"/>
      <line x1="296" y1="228" x2="296" y2="188" class="dg-line" marker-end="url(#k3-arrow)"/>
      <line x1="364" y1="228" x2="364" y2="188" class="dg-line-dashed" marker-end="url(#k3-arrow)"/>
      <line x1="504" y1="154" x2="432" y2="154" class="dg-line-link" marker-end="url(#k3-arrow-link)"/>
      <rect x="166" y="132" width="52" height="14" rx="2" class="dg-mask"/>
      <text x="192" y="142" text-anchor="middle" class="dg-edge-focal">STATE</text>
      <rect x="442" y="132" width="52" height="14" rx="2" class="dg-mask"/>
      <text x="468" y="142" text-anchor="middle" class="dg-edge-link">WATCH</text>
      <rect x="36" y="44" width="120" height="48" rx="6" class="dg-mask"/>
      <rect x="36" y="44" width="120" height="48" rx="6" class="dg-node"/>
      <text x="96" y="66" text-anchor="middle" class="dg-name">kubectl / CI</text>
      <text x="96" y="82" text-anchor="middle" class="dg-sub">HTTPS YAML/JSON</text>
      <rect x="484" y="44" width="140" height="52" rx="6" class="dg-mask"/>
      <rect x="484" y="44" width="140" height="52" rx="6" class="dg-node"/>
      <text x="554" y="67" text-anchor="middle" class="dg-name">kube-scheduler</text>
      <text x="554" y="84" text-anchor="middle" class="dg-sub">assigns Pod → Node</text>
      <rect x="36" y="120" width="120" height="68" rx="6" class="dg-mask"/>
      <rect x="36" y="120" width="120" height="68" rx="6" class="dg-node"/>
      <rect x="44" y="128" width="38" height="12" rx="2" class="dg-chip"/>
      <text x="63" y="137" text-anchor="middle" class="dg-tag">STORE</text>
      <text x="96" y="158" text-anchor="middle" class="dg-name">etcd</text>
      <text x="96" y="175" text-anchor="middle" class="dg-sub">key-value truth</text>
      <rect x="228" y="120" width="204" height="68" rx="6" class="dg-mask"/>
      <rect x="228" y="120" width="204" height="68" rx="6" class="dg-focal"/>
      <rect x="236" y="128" width="32" height="12" rx="2" class="dg-chip-focal"/>
      <text x="252" y="137" text-anchor="middle" class="dg-tag-focal">HUB</text>
      <text x="330" y="156" text-anchor="middle" class="dg-name-focal">kube-apiserver</text>
      <text x="330" y="174" text-anchor="middle" class="dg-sub-focal">auth · validation · watches</text>
      <rect x="504" y="120" width="120" height="68" rx="6" class="dg-mask"/>
      <rect x="504" y="120" width="120" height="68" rx="6" class="dg-link-box"/>
      <text x="564" y="150" text-anchor="middle" class="dg-name">Worker nodes</text>
      <text x="564" y="168" text-anchor="middle" class="dg-sub">kubelet &amp; proxy</text>
      <rect x="116" y="228" width="200" height="56" rx="6" class="dg-mask"/>
      <rect x="116" y="228" width="200" height="56" rx="6" class="dg-node"/>
      <text x="216" y="252" text-anchor="middle" class="dg-name">kube-controller-manager</text>
      <text x="216" y="270" text-anchor="middle" class="dg-sub">Deployment, RS &amp; Node loops</text>
      <rect x="344" y="228" width="204" height="56" rx="6" class="dg-mask"/>
      <rect x="344" y="228" width="204" height="56" rx="6" class="dg-ghost"/>
      <text x="446" y="252" text-anchor="middle" class="dg-name">cloud-controller-manager</text>
      <text x="446" y="270" text-anchor="middle" class="dg-sub">optional: cloud LBs &amp; disks</text>
      <line x1="20" y1="316" x2="640" y2="316" class="dg-rule"/>
      <rect x="20" y="328" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="40" y="337" class="dg-legend">Focal: sole etcd gateway</text>
      <rect x="196" y="328" width="14" height="10" rx="2" class="dg-ghost"/>
      <text x="216" y="337" class="dg-legend">Optional cloud link</text>
      <text x="640" y="337" text-anchor="end" class="dg-callout">Never runs your app containers directly.</text>
    </svg>
  </div>
  <figcaption><strong>Five focused specialists.</strong> Because every component talks only through <code>kube-apiserver</code>, permissions, audit logging, and validation happen in one place.</figcaption>
</figure>

Here is what each Control Plane component actually does in plain English:

1. **`kube-apiserver` (the front desk):** Every `kubectl` command, controller update, scheduler decision, and node heartbeat enters here over HTTPS. It checks authentication, Admission/RBAC permissions, and schema validity—and is the **only** component allowed to read or write `etcd`.
2. **`etcd` (the cluster memory):** A consistent, distributed key–value store holding every object's desired `spec` and current `status`. Back up `etcd`, and you have backed up the cluster's brain.
3. **`kube-scheduler` (the matchmaker):** Watches `kube-apiserver` for newly created Pods whose `nodeName` is still blank. It filters out unsuitable nodes (not enough RAM/CPU, wrong architecture, taints), scores the remaining candidates, and writes the chosen `nodeName` back to the API Server. **It never starts a container itself.**
4. **`kube-controller-manager` (the background loops):** One binary bundling the cluster's core reconciliation loops—the Deployment controller, ReplicaSet controller, Node controller (noticing unresponsive machines), ServiceAccount controller, and EndpointSlice controller.
5. **`cloud-controller-manager` (optional cloud bridge):** Present when running on AWS, GCP, Azure, or a cloud provider; translates Kubernetes requests like `type: LoadBalancer` Services or cloud block volumes into provider API calls. Bare-metal or local `kind` clusters work fine without it.

---

## Inside a Worker Node: the components that run containers

Now zoom into **one Worker Node**—where the control plane's plans turn into real Linux processes from Part 1. Every worker node runs three essential system components on top of its **Host Linux Kernel**:

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 04 · Worker node architecture</p>
    <p class="diagram-heading">Inside a worker node: kubelet, CRI runtime, networking, and Linux</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 360" role="img" aria-labelledby="k4-node-components-title k4-node-components-desc">
      <title id="k4-node-components-title">Kubernetes worker node components</title>
      <desc id="k4-node-components-desc">On each worker node, focal kubelet watches kube-apiserver and instructs the CRI container runtime (containerd or CRI-O) to start Pods, while kube-proxy and CNI configure virtual Service IPs and Pod networking over the host Linux kernel.</desc>
      <defs>
        <pattern id="k4-dots" width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.85" class="dg-dot"/>
        </pattern>
        <marker id="k4-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow"/>
        </marker>
        <marker id="k4-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-accent"/>
        </marker>
        <marker id="k4-arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-link"/>
        </marker>
      </defs>
      <rect width="660" height="360" class="dg-bg"/>
      <rect width="660" height="360" fill="url(#k4-dots)" opacity="0.55"/>
      <rect x="20" y="80" width="620" height="232" rx="8" class="dg-zone"/>
      <rect x="32" y="84" width="184" height="12" rx="2" class="dg-mask"/>
      <text x="124" y="93" text-anchor="middle" class="dg-tag">WORKER NODE · LINUX HOST</text>
      <line x1="256" y1="56" x2="256" y2="112" class="dg-line-accent" marker-end="url(#k4-arrow-accent)"/>
      <line x1="404" y1="56" x2="404" y2="112" class="dg-line-link" marker-end="url(#k4-arrow-link)"/>
      <line x1="176" y1="168" x2="176" y2="196" class="dg-line-accent" marker-end="url(#k4-arrow-accent)"/>
      <line x1="288" y1="222" x2="372" y2="222" class="dg-line-accent" marker-end="url(#k4-arrow-accent)"/>
      <line x1="484" y1="168" x2="484" y2="196" class="dg-line-link" marker-end="url(#k4-arrow-link)"/>
      <rect x="192" y="60" width="56" height="14" rx="2" class="dg-mask"/>
      <text x="220" y="70" text-anchor="middle" class="dg-edge-focal">POD SPEC</text>
      <rect x="412" y="60" width="64" height="14" rx="2" class="dg-mask"/>
      <text x="444" y="70" text-anchor="middle" class="dg-edge-link">ENDPOINTS</text>
      <rect x="116" y="174" width="52" height="14" rx="2" class="dg-mask"/>
      <text x="142" y="184" text-anchor="middle" class="dg-edge-focal">CRI API</text>
      <rect x="308" y="200" width="44" height="14" rx="2" class="dg-mask"/>
      <text x="330" y="210" text-anchor="middle" class="dg-edge-focal">SPAWN</text>
      <rect x="116" y="16" width="428" height="40" rx="6" class="dg-mask"/>
      <rect x="116" y="16" width="428" height="40" rx="6" class="dg-node"/>
      <text x="330" y="40" text-anchor="middle" class="dg-name">Control Plane · kube-apiserver</text>
      <rect x="64" y="112" width="224" height="56" rx="6" class="dg-mask"/>
      <rect x="64" y="112" width="224" height="56" rx="6" class="dg-focal"/>
      <rect x="72" y="120" width="42" height="12" rx="2" class="dg-chip-focal"/>
      <text x="93" y="129" text-anchor="middle" class="dg-tag-focal">AGENT</text>
      <text x="184" y="138" text-anchor="middle" class="dg-name-focal">kubelet</text>
      <text x="184" y="155" text-anchor="middle" class="dg-sub-focal">node captain · probes &amp; mounts</text>
      <rect x="372" y="112" width="224" height="56" rx="6" class="dg-mask"/>
      <rect x="372" y="112" width="224" height="56" rx="6" class="dg-link-box"/>
      <rect x="380" y="120" width="32" height="12" rx="2" class="dg-chip-link"/>
      <text x="396" y="129" text-anchor="middle" class="dg-tag-link">NET</text>
      <text x="492" y="138" text-anchor="middle" class="dg-name">kube-proxy &amp; CNI</text>
      <text x="492" y="155" text-anchor="middle" class="dg-sub">Pod IPs &amp; Service packet rules</text>
      <rect x="64" y="196" width="224" height="52" rx="6" class="dg-mask"/>
      <rect x="64" y="196" width="224" height="52" rx="6" class="dg-node"/>
      <rect x="72" y="204" width="32" height="12" rx="2" class="dg-chip"/>
      <text x="88" y="213" text-anchor="middle" class="dg-tag">CRI</text>
      <text x="184" y="220" text-anchor="middle" class="dg-name">Container runtime</text>
      <text x="184" y="236" text-anchor="middle" class="dg-sub">containerd / CRI-O → runc</text>
      <rect x="372" y="196" width="224" height="52" rx="6" class="dg-mask"/>
      <rect x="372" y="196" width="224" height="52" rx="6" class="dg-node"/>
      <rect x="380" y="204" width="36" height="12" rx="2" class="dg-chip"/>
      <text x="398" y="213" text-anchor="middle" class="dg-tag">PODS</text>
      <text x="492" y="220" text-anchor="middle" class="dg-name">Running Pods</text>
      <text x="492" y="236" text-anchor="middle" class="dg-sub">your app containers</text>
      <rect x="64" y="260" width="532" height="36" rx="4" class="dg-mask"/>
      <rect x="64" y="260" width="532" height="36" rx="4" class="dg-node-muted"/>
      <text x="330" y="282" text-anchor="middle" class="dg-sub">Host Linux kernel · namespaces · cgroups v2 · OverlayFS · nftables / eBPF</text>
      <line x1="20" y1="324" x2="640" y2="324" class="dg-rule"/>
      <line x1="20" y1="340" x2="44" y2="340" class="dg-line-accent" marker-end="url(#k4-arrow-accent)"/>
      <text x="52" y="344" class="dg-legend">Focal: CRI execution</text>
      <line x1="188" y1="340" x2="212" y2="340" class="dg-line-link" marker-end="url(#k4-arrow-link)"/>
      <text x="220" y="344" class="dg-legend">Pod &amp; Service network</text>
      <text x="640" y="344" text-anchor="end" class="dg-callout">No dockerd needed on the worker.</text>
    </svg>
  </div>
  <figcaption><strong>Part 1 meets Part 2 right at the bottom bar.</strong> <code>kubelet</code> speaks the Container Runtime Interface (CRI) to <code>containerd</code> or <code>CRI-O</code>, which invokes <code>runc</code> or <code>crun</code> to configure the exact Linux namespaces and cgroups from Part 1.</figcaption>
</figure>

Meet the three worker node residents:

1. **`kubelet` (the node captain):** Runs as a system service on every node. It watches `kube-apiserver` for Pods assigned to *its* `nodeName`, asks the container runtime to start their containers, mounts volumes, runs health checks (`livenessProbe` and `readinessProbe`), and reports node/Pod status back to the API Server.
2. **Container Runtime (`containerd` or `CRI-O`):** Implements Kubernetes's **Container Runtime Interface (CRI)**. It pulls standard OCI images from registries (built by Docker, Podman, or any OCI builder) and uses `runc` or `crun` to create the Linux namespaces, cgroups, and OverlayFS mounts.
3. **`kube-proxy` + CNI plugin (the network plumbers):** A **CNI (Container Network Interface)** plugin gives every Pod its own cluster-routable IP address and `veth` interface so Pods on different nodes can talk directly without NAT. Meanwhile, **`kube-proxy`** watches Services and EndpointSlices on the API Server and programs fast kernel forwarding rules (`nftables`, `iptables`, `IPVS`, or eBPF in modern CNI replacements) so virtual Service IPs reach healthy Pods anywhere in the cluster.

---

## Step by step: what happens after `kubectl apply`?

Beginners often assume `kube-apiserver` SSHes into a worker node and starts a container directly. **It doesn't.** Every component coordinates asynchronously by watching and updating records on `kube-apiserver`:

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 05 · Sequence</p>
    <p class="diagram-heading">From <code>kubectl apply</code> to a running container (zero direct push)</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 348" role="img" aria-labelledby="k5-apply-sequence-title k5-apply-sequence-desc">
      <title id="k5-apply-sequence-title">Sequence of events after kubectl apply</title>
      <desc id="k5-apply-sequence-desc">kubectl posts a Deployment to API Server; Controller Manager watches and creates unscheduled Pods; Scheduler watches and binds a nodeName; Worker kubelet watches its assigned Pod, starts the container via CRI, and reports Ready.</desc>
      <defs>
        <pattern id="k5-dots" width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.85" class="dg-dot"/>
        </pattern>
        <marker id="k5-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow"/>
        </marker>
        <marker id="k5-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-accent"/>
        </marker>
        <marker id="k5-arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-link"/>
        </marker>
      </defs>
      <rect width="660" height="348" class="dg-bg"/>
      <rect width="660" height="348" fill="url(#k5-dots)" opacity="0.55"/>
      <line x1="64" y1="68" x2="64" y2="296" class="dg-lifeline"/>
      <line x1="196" y1="68" x2="196" y2="296" class="dg-lifeline"/>
      <line x1="332" y1="68" x2="332" y2="296" class="dg-lifeline"/>
      <line x1="464" y1="68" x2="464" y2="296" class="dg-lifeline"/>
      <line x1="596" y1="68" x2="596" y2="296" class="dg-lifeline"/>
      <line x1="64" y1="104" x2="196" y2="104" class="dg-line-link" marker-end="url(#k5-arrow-link)"/>
      <line x1="196" y1="144" x2="332" y2="144" class="dg-line-dashed" marker-end="url(#k5-arrow)"/>
      <line x1="332" y1="176" x2="196" y2="176" class="dg-line" marker-end="url(#k5-arrow)"/>
      <line x1="464" y1="216" x2="196" y2="216" class="dg-line" marker-end="url(#k5-arrow)"/>
      <line x1="196" y1="252" x2="596" y2="252" class="dg-line-dashed" marker-end="url(#k5-arrow)"/>
      <line x1="596" y1="284" x2="196" y2="284" class="dg-line-accent" marker-end="url(#k5-arrow-accent)"/>
      <rect x="82" y="82" width="96" height="14" rx="2" class="dg-mask"/>
      <text x="130" y="92" text-anchor="middle" class="dg-edge-link">1. POST DEPLOY</text>
      <rect x="216" y="122" width="96" height="14" rx="2" class="dg-mask"/>
      <text x="264" y="132" text-anchor="middle" class="dg-edge">2. WATCH EVENT</text>
      <rect x="216" y="154" width="96" height="14" rx="2" class="dg-mask"/>
      <text x="264" y="164" text-anchor="middle" class="dg-edge">3. CREATE PODS</text>
      <rect x="282" y="194" width="96" height="14" rx="2" class="dg-mask"/>
      <text x="330" y="204" text-anchor="middle" class="dg-edge">4. BIND NODE</text>
      <rect x="348" y="230" width="96" height="14" rx="2" class="dg-mask"/>
      <text x="396" y="240" text-anchor="middle" class="dg-edge">5. POD BOUND</text>
      <rect x="340" y="262" width="112" height="14" rx="2" class="dg-mask"/>
      <text x="396" y="272" text-anchor="middle" class="dg-edge-focal">6. START &amp; READY</text>
      <rect x="20" y="24" width="88" height="44" rx="6" class="dg-mask"/>
      <rect x="20" y="24" width="88" height="44" rx="6" class="dg-node"/>
      <text x="64" y="44" text-anchor="middle" class="dg-name">kubectl</text>
      <text x="64" y="59" text-anchor="middle" class="dg-sub">you / CI</text>
      <rect x="144" y="24" width="104" height="44" rx="6" class="dg-mask"/>
      <rect x="144" y="24" width="104" height="44" rx="6" class="dg-focal"/>
      <text x="196" y="44" text-anchor="middle" class="dg-name-focal">API Server</text>
      <text x="196" y="59" text-anchor="middle" class="dg-sub-focal">+ etcd store</text>
      <rect x="280" y="24" width="104" height="44" rx="6" class="dg-mask"/>
      <rect x="280" y="24" width="104" height="44" rx="6" class="dg-node"/>
      <text x="332" y="44" text-anchor="middle" class="dg-name">Controllers</text>
      <text x="332" y="59" text-anchor="middle" class="dg-sub">Deploy &amp; RS</text>
      <rect x="412" y="24" width="104" height="44" rx="6" class="dg-mask"/>
      <rect x="412" y="24" width="104" height="44" rx="6" class="dg-node"/>
      <text x="464" y="44" text-anchor="middle" class="dg-name">Scheduler</text>
      <text x="464" y="59" text-anchor="middle" class="dg-sub">node picker</text>
      <rect x="544" y="24" width="100" height="44" rx="6" class="dg-mask"/>
      <rect x="544" y="24" width="100" height="44" rx="6" class="dg-node"/>
      <text x="594" y="44" text-anchor="middle" class="dg-name">kubelet</text>
      <text x="594" y="59" text-anchor="middle" class="dg-sub">+ runtime</text>
      <line x1="20" y1="312" x2="640" y2="312" class="dg-rule"/>
      <line x1="20" y1="328" x2="44" y2="328" class="dg-line" marker-end="url(#k5-arrow)"/>
      <text x="52" y="332" class="dg-legend">API write</text>
      <line x1="140" y1="328" x2="164" y2="328" class="dg-line-dashed" marker-end="url(#k5-arrow)"/>
      <text x="172" y="332" class="dg-legend">Watch notification</text>
      <line x1="316" y1="328" x2="340" y2="328" class="dg-line-accent" marker-end="url(#k5-arrow-accent)"/>
      <text x="348" y="332" class="dg-legend">Focal: container live &amp; Ready</text>
    </svg>
  </div>
  <figcaption><strong>Why watch-based choreography scales.</strong> If a worker node briefly loses Wi-Fi or network connectivity, nothing crashes in the control plane—the moment <code>kubelet</code> reconnects, it reads the current assigned state and catches up.</figcaption>
</figure>

---

## What is a Pod (in Linux terms from Part 1)?

Why did Kubernetes invent the **[Pod](https://kubernetes.io/docs/concepts/workloads/pods/)** instead of scheduling raw containers?

Remember from Part 1 that Linux namespaces are modular—you can give two processes **separate filesystems (`mnt` namespaces)** while letting them **share one network stack (`net` namespace)**. That exact combination is a Pod!

When `kubelet` creates a Pod on a worker node, the runtime first creates a tiny Pod sandbox holding **one IP address, one `localhost`, and any shared Pod volumes**, then starts your container(s) inside that shared network sandbox:

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 06 · Nested containment</p>
    <p class="diagram-heading">A Pod shares one network namespace while keeping filesystems separate</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 288" role="img" aria-labelledby="k6-pod-anatomy-title k6-pod-anatomy-desc">
      <title id="k6-pod-anatomy-title">Inside a Kubernetes Pod in Linux terms</title>
      <desc id="k6-pod-anatomy-desc">Inside one Pod sandbox on a worker node, the main Nginx container and an optional sidecar helper each keep their own root filesystem and cgroup budget, while sharing one network namespace (IP 10.244.1.18 and localhost) and an optional mounted volume.</desc>
      <defs>
        <pattern id="k6-dots" width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.85" class="dg-dot"/>
        </pattern>
      </defs>
      <rect width="660" height="288" class="dg-bg"/>
      <rect width="660" height="288" fill="url(#k6-dots)" opacity="0.55"/>
      <rect x="20" y="20" width="620" height="216" rx="8" class="dg-zone"/>
      <rect x="32" y="24" width="196" height="12" rx="2" class="dg-mask"/>
      <text x="130" y="33" text-anchor="middle" class="dg-tag">POD SANDBOX · SCHEDULED TOGETHER</text>
      <rect x="40" y="52" width="188" height="96" rx="6" class="dg-mask"/>
      <rect x="40" y="52" width="188" height="96" rx="6" class="dg-node"/>
      <rect x="48" y="60" width="32" height="12" rx="2" class="dg-chip"/>
      <text x="64" y="69" text-anchor="middle" class="dg-tag">APP</text>
      <text x="134" y="92" text-anchor="middle" class="dg-name">Web container</text>
      <text x="134" y="110" text-anchor="middle" class="dg-sub">nginx (:80)</text>
      <text x="134" y="128" text-anchor="middle" class="dg-sub">own / rootfs &amp; cgroup</text>
      <rect x="244" y="52" width="188" height="96" rx="6" class="dg-mask"/>
      <rect x="244" y="52" width="188" height="96" rx="6" class="dg-ghost"/>
      <rect x="252" y="60" width="32" height="12" rx="2" class="dg-chip"/>
      <text x="268" y="69" text-anchor="middle" class="dg-tag">OPT</text>
      <text x="338" y="92" text-anchor="middle" class="dg-name">Sidecar helper</text>
      <text x="338" y="110" text-anchor="middle" class="dg-sub">log / metrics agent</text>
      <text x="338" y="128" text-anchor="middle" class="dg-sub">own / rootfs &amp; cgroup</text>
      <rect x="448" y="52" width="172" height="96" rx="6" class="dg-mask"/>
      <rect x="448" y="52" width="172" height="96" rx="6" class="dg-node-muted"/>
      <rect x="456" y="60" width="32" height="12" rx="2" class="dg-chip"/>
      <text x="472" y="69" text-anchor="middle" class="dg-tag">VOL</text>
      <text x="534" y="92" text-anchor="middle" class="dg-name">Shared volume</text>
      <text x="534" y="110" text-anchor="middle" class="dg-sub">/var/log/nginx</text>
      <text x="534" y="128" text-anchor="middle" class="dg-sub">mounted in both</text>
      <rect x="40" y="168" width="580" height="48" rx="6" class="dg-mask"/>
      <rect x="40" y="168" width="580" height="48" rx="6" class="dg-focal"/>
      <text x="330" y="190" text-anchor="middle" class="dg-name-focal">Shared Linux network namespace · Pod IP 10.244.1.18 · shared localhost</text>
      <text x="330" y="207" text-anchor="middle" class="dg-sub-focal">Sidecar can call http://127.0.0.1:80 directly; two containers cannot both bind :80</text>
      <line x1="20" y1="252" x2="640" y2="252" class="dg-rule"/>
      <rect x="20" y="264" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="40" y="273" class="dg-legend">Focal: shared Pod network</text>
      <rect x="208" y="264" width="14" height="10" rx="2" class="dg-ghost"/>
      <text x="228" y="273" class="dg-legend">Optional helper container</text>
      <text x="640" y="273" text-anchor="end" class="dg-callout">Most Pods run just one container.</text>
    </svg>
  </div>
  <figcaption><strong>Why three copies = three Pods, never three Nginx containers in one Pod.</strong> Stuffing three Nginx servers into one Pod would cause an immediate port <code>80</code> collision on <code>localhost</code> and put all three copies on the same machine.</figcaption>
</figure>

---

## Deployments, ReplicaSets, and cross-node self-healing

You rarely create bare Pods directly, because a bare Pod is mortal: if the machine hosting it dies, nobody recreates a bare Pod elsewhere.

Instead, you create a **[Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/)**. A Deployment holds your **Pod template** (which image, ports, probes, and resource limits each Pod should have) and your desired **`replicas` count**. Behind the scenes, the Deployment creates a **ReplicaSet** to maintain the Pod count for that template version:

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 07 · Ownership &amp; self-healing</p>
    <p class="diagram-heading">When Worker 2 goes dark, a fresh Pod D replaces lost Pod B</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 324" role="img" aria-labelledby="k7-deployment-healing-title k7-deployment-healing-desc">
      <title id="k7-deployment-healing-title">Deployment and ReplicaSet replacing a Pod across worker nodes</title>
      <desc id="k7-deployment-healing-desc">Deployment hello-web owns ReplicaSet hello-web-7f8c, which maintains three Pods; when Worker 2 fails and Pod B is lost, a new Pod D is scheduled onto healthy Worker 3 to restore three running replicas.</desc>
      <defs>
        <pattern id="k7-dots" width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.85" class="dg-dot"/>
        </pattern>
        <marker id="k7-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow"/>
        </marker>
        <marker id="k7-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-accent"/>
        </marker>
      </defs>
      <rect width="660" height="324" class="dg-bg"/>
      <rect width="660" height="324" fill="url(#k7-dots)" opacity="0.55"/>
      <rect x="20" y="176" width="188" height="96" rx="8" class="dg-zone"/>
      <rect x="32" y="180" width="84" height="12" rx="2" class="dg-mask"/>
      <text x="74" y="189" text-anchor="middle" class="dg-tag">WORKER 1</text>
      <rect x="236" y="176" width="188" height="96" rx="8" class="dg-zone-dashed"/>
      <rect x="248" y="180" width="124" height="12" rx="2" class="dg-mask"/>
      <text x="310" y="189" text-anchor="middle" class="dg-tag">WORKER 2 · OFFLINE</text>
      <rect x="452" y="176" width="188" height="96" rx="8" class="dg-zone"/>
      <rect x="464" y="180" width="84" height="12" rx="2" class="dg-mask"/>
      <text x="506" y="189" text-anchor="middle" class="dg-tag">WORKER 3</text>
      <line x1="330" y1="68" x2="330" y2="92" class="dg-line" marker-end="url(#k7-arrow)"/>
      <path d="M 275,140 V 152 Q 275,160 267,160 H 122 Q 114,160 114,168 V 208" class="dg-line" marker-end="url(#k7-arrow)"/>
      <line x1="330" y1="140" x2="330" y2="208" class="dg-line-dashed" marker-end="url(#k7-arrow)"/>
      <path d="M 385,140 V 152 Q 385,160 393,160 H 492 Q 500,160 500,168 V 208" class="dg-line" marker-end="url(#k7-arrow)"/>
      <path d="M 440,116 H 584 Q 592,116 592,124 V 208" class="dg-line-accent" marker-end="url(#k7-arrow-accent)"/>
      <rect x="520" y="94" width="60" height="14" rx="2" class="dg-mask"/>
      <text x="550" y="104" text-anchor="middle" class="dg-edge-focal">REPLACE</text>
      <rect x="220" y="20" width="220" height="48" rx="6" class="dg-mask"/>
      <rect x="220" y="20" width="220" height="48" rx="6" class="dg-node"/>
      <text x="330" y="42" text-anchor="middle" class="dg-name">Deployment · hello-web</text>
      <text x="330" y="58" text-anchor="middle" class="dg-sub">template + rollout strategy</text>
      <rect x="220" y="92" width="220" height="48" rx="6" class="dg-mask"/>
      <rect x="220" y="92" width="220" height="48" rx="6" class="dg-node"/>
      <text x="330" y="114" text-anchor="middle" class="dg-name">ReplicaSet · replicas: 3</text>
      <text x="330" y="130" text-anchor="middle" class="dg-sub">enforces live Pod count</text>
      <rect x="54" y="208" width="120" height="48" rx="6" class="dg-mask"/>
      <rect x="54" y="208" width="120" height="48" rx="6" class="dg-node"/>
      <text x="114" y="230" text-anchor="middle" class="dg-name">Pod A</text>
      <text x="114" y="246" text-anchor="middle" class="dg-sub">10.244.1.4</text>
      <rect x="270" y="208" width="120" height="48" rx="6" class="dg-mask"/>
      <rect x="270" y="208" width="120" height="48" rx="6" class="dg-ghost"/>
      <text x="330" y="230" text-anchor="middle" class="dg-name">Pod B (lost)</text>
      <text x="330" y="246" text-anchor="middle" class="dg-sub">unreachable</text>
      <rect x="460" y="208" width="80" height="48" rx="6" class="dg-mask"/>
      <rect x="460" y="208" width="80" height="48" rx="6" class="dg-node"/>
      <text x="500" y="230" text-anchor="middle" class="dg-name">Pod C</text>
      <text x="500" y="246" text-anchor="middle" class="dg-sub">.3.6</text>
      <rect x="552" y="208" width="80" height="48" rx="6" class="dg-mask"/>
      <rect x="552" y="208" width="80" height="48" rx="6" class="dg-focal"/>
      <text x="592" y="230" text-anchor="middle" class="dg-name-focal">Pod D</text>
      <text x="592" y="246" text-anchor="middle" class="dg-sub-focal">new .3.9</text>
      <line x1="20" y1="288" x2="640" y2="288" class="dg-rule"/>
      <rect x="20" y="300" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="40" y="309" class="dg-legend">Focal: replacement Pod on healthy node</text>
      <rect x="272" y="300" width="14" height="10" rx="2" class="dg-ghost"/>
      <text x="292" y="309" class="dg-legend">Failed node / lost Pod</text>
    </svg>
  </div>
  <figcaption><strong>Restart vs. replacement.</strong> Notice that <code>Pod B</code> isn't "moved" with its memory intact—<code>Pod D</code> starts fresh from the OCI image with a brand-new Pod name and IP.</figcaption>
</figure>

Separating the three failure modes makes cluster behavior completely predictable:

| What failed | Who notices | What Kubernetes does | What survives |
| --- | --- | --- | --- |
| **Container process exits** | `kubelet` on that node | Restarts the container in-place inside the **same Pod** (with exponential `CrashLoopBackOff` delay if it keeps crashing). | Pod name, Pod IP, and Pod-level volumes stay intact. |
| **Pod is deleted / evicted** | `ReplicaSet` controller | Creates a **brand-new Pod**; `kube-scheduler` places it on a suitable node. | Only data in external databases or `PersistentVolume`s survives. |
| **Entire worker node dies** | Node controller + `ReplicaSet` | Marks node `NotReady`; after eviction timeout, schedules replacement Pods onto surviving nodes with spare capacity. | Cluster-level Service address and external volumes survive. |

---

## Services and Gateways: stable addresses inside and outside

Look back at Figure 07: `Pod B` (`10.244.2.7`) vanished and `Pod D` (`10.244.3.9`) appeared. If your frontend hardcoded `10.244.2.7`, every failover or rollout would break callers.

A **[Service](https://kubernetes.io/docs/concepts/services-networking/service/)** solves internal discovery with two decoupled ideas:

1. **Labels and selectors:** Every Pod gets key–value tags such as `app: hello-web`. A Service doesn't hold a static list of Deployment names—it simply declares `selector: { app: hello-web }`.
2. **Readiness gating:** Existing is not the same as being ready to serve traffic. Only Pods that both match the label **and** pass their `readinessProbe` enter the Service's active endpoint list:

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 08 · Service discovery &amp; readiness</p>
    <p class="diagram-heading">A Service gives one stable address—and skips unready Pods</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 284" role="img" aria-labelledby="k8-service-readiness-title k8-service-readiness-desc">
      <title id="k8-service-readiness-title">Kubernetes Service routing to Ready Pods by label selector</title>
      <desc id="k8-service-readiness-desc">A caller sends HTTP traffic to the stable Service hello-web on port 80; the Service forwards requests to Ready Pods A and C matching app=hello-web, while holding back starting Pod D until its readiness probe succeeds.</desc>
      <defs>
        <pattern id="k8-dots" width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.85" class="dg-dot"/>
        </pattern>
        <marker id="k8-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow"/>
        </marker>
        <marker id="k8-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-accent"/>
        </marker>
        <marker id="k8-arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-link"/>
        </marker>
      </defs>
      <rect width="660" height="284" class="dg-bg"/>
      <rect width="660" height="284" fill="url(#k8-dots)" opacity="0.55"/>
      <line x1="140" y1="120" x2="196" y2="120" class="dg-line-link" marker-end="url(#k8-arrow-link)"/>
      <path d="M 388,100 H 412 Q 420,100 420,92 V 64 Q 420,56 428,56 H 460" class="dg-line-accent" marker-end="url(#k8-arrow-accent)"/>
      <line x1="388" y1="120" x2="460" y2="120" class="dg-line-accent" marker-end="url(#k8-arrow-accent)"/>
      <path d="M 388,140 H 412 Q 420,140 420,148 V 184 Q 420,192 428,192 H 444" class="dg-line-dashed"/>
      <line x1="444" y1="182" x2="444" y2="202" class="dg-line-accent"/>
      <rect x="148" y="98" width="40" height="14" rx="2" class="dg-mask"/>
      <text x="168" y="108" text-anchor="middle" class="dg-edge-link">DNS</text>
      <rect x="394" y="204" width="56" height="14" rx="2" class="dg-mask"/>
      <text x="422" y="214" text-anchor="middle" class="dg-edge">HELD BACK</text>
      <rect x="20" y="92" width="120" height="56" rx="6" class="dg-mask"/>
      <rect x="20" y="92" width="120" height="56" rx="6" class="dg-node"/>
      <text x="80" y="116" text-anchor="middle" class="dg-name">Caller Pod</text>
      <text x="80" y="134" text-anchor="middle" class="dg-sub">http://hello-web</text>
      <rect x="196" y="84" width="192" height="72" rx="6" class="dg-mask"/>
      <rect x="196" y="84" width="192" height="72" rx="6" class="dg-focal"/>
      <rect x="204" y="92" width="32" height="12" rx="2" class="dg-chip-focal"/>
      <text x="220" y="101" text-anchor="middle" class="dg-tag-focal">SVC</text>
      <text x="296" y="118" text-anchor="middle" class="dg-name-focal">Service · hello-web:80</text>
      <text x="296" y="136" text-anchor="middle" class="dg-sub-focal">selector: app=hello-web</text>
      <rect x="460" y="32" width="180" height="48" rx="6" class="dg-mask"/>
      <rect x="460" y="32" width="180" height="48" rx="6" class="dg-node"/>
      <text x="550" y="54" text-anchor="middle" class="dg-name">Pod A · Ready</text>
      <text x="550" y="70" text-anchor="middle" class="dg-sub">10.244.1.4:80</text>
      <rect x="460" y="96" width="180" height="48" rx="6" class="dg-mask"/>
      <rect x="460" y="96" width="180" height="48" rx="6" class="dg-node"/>
      <text x="550" y="118" text-anchor="middle" class="dg-name">Pod C · Ready</text>
      <text x="550" y="134" text-anchor="middle" class="dg-sub">10.244.3.6:80</text>
      <rect x="460" y="168" width="180" height="52" rx="6" class="dg-mask"/>
      <rect x="460" y="168" width="180" height="52" rx="6" class="dg-ghost"/>
      <text x="550" y="190" text-anchor="middle" class="dg-name">Pod D · Starting</text>
      <text x="550" y="208" text-anchor="middle" class="dg-sub">readinessProbe pending</text>
      <line x1="20" y1="244" x2="640" y2="244" class="dg-rule"/>
      <line x1="20" y1="260" x2="44" y2="260" class="dg-line-accent" marker-end="url(#k8-arrow-accent)"/>
      <text x="52" y="264" class="dg-legend">Focal: traffic to Ready endpoints</text>
      <rect x="256" y="254" width="14" height="10" rx="2" class="dg-ghost"/>
      <text x="276" y="264" class="dg-legend">Excluded until probe passes</text>
    </svg>
  </div>
  <figcaption><strong>Loose coupling via labels.</strong> Your Deployment and Service never reference each other by name—both simply agree on the label <code>app: hello-web</code>.</figcaption>
</figure>

### How does outside traffic reach that Service?

By default, a Service (`ClusterIP`) is private to the cluster. To expose a web application to external browsers cleanly, Kubernetes separates **edge entry (Gateway / Ingress / LoadBalancer)** from **internal service routing**:

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 09 · North-south traffic flow</p>
    <p class="diagram-heading">Internet traffic enters through a Gateway, then hits your Service</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 220" role="img" aria-labelledby="k9-gateway-flow-title k9-gateway-flow-desc">
      <title id="k9-gateway-flow-title">External HTTP traffic flow from browser through Gateway and Service to Pod</title>
      <desc id="k9-gateway-flow-desc">An external browser connects over HTTPS to a cluster edge Gateway or Load Balancer, which terminates TLS and routes by hostname or path to the internal Service hello-web:80, which forwards to a Ready Pod.</desc>
      <defs>
        <pattern id="k9-dots" width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.85" class="dg-dot"/>
        </pattern>
        <marker id="k9-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow"/>
        </marker>
        <marker id="k9-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-accent"/>
        </marker>
        <marker id="k9-arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
          <polygon points="0 0, 8 3, 0 6" class="dg-arrow-link"/>
        </marker>
      </defs>
      <rect width="660" height="220" class="dg-bg"/>
      <rect width="660" height="220" fill="url(#k9-dots)" opacity="0.55"/>
      <rect x="164" y="24" width="476" height="136" rx="8" class="dg-zone"/>
      <rect x="176" y="28" width="132" height="12" rx="2" class="dg-mask"/>
      <text x="242" y="37" text-anchor="middle" class="dg-tag">CLUSTER BOUNDARY</text>
      <line x1="128" y1="96" x2="184" y2="96" class="dg-line-link" marker-end="url(#k9-arrow-link)"/>
      <line x1="320" y1="96" x2="368" y2="96" class="dg-line-accent" marker-end="url(#k9-arrow-accent)"/>
      <line x1="488" y1="96" x2="532" y2="96" class="dg-line" marker-end="url(#k9-arrow)"/>
      <rect x="134" y="74" width="44" height="14" rx="2" class="dg-mask"/>
      <text x="156" y="84" text-anchor="middle" class="dg-edge-link">HTTPS</text>
      <rect x="324" y="74" width="40" height="14" rx="2" class="dg-mask"/>
      <text x="344" y="84" text-anchor="middle" class="dg-edge-focal">ROUTE</text>
      <rect x="20" y="64" width="108" height="64" rx="6" class="dg-mask"/>
      <rect x="20" y="64" width="108" height="64" rx="6" class="dg-node"/>
      <text x="74" y="92" text-anchor="middle" class="dg-name">Browser</text>
      <text x="74" y="110" text-anchor="middle" class="dg-sub">public user</text>
      <rect x="184" y="64" width="136" height="64" rx="6" class="dg-mask"/>
      <rect x="184" y="64" width="136" height="64" rx="6" class="dg-focal"/>
      <text x="252" y="92" text-anchor="middle" class="dg-name-focal">Gateway / LB</text>
      <text x="252" y="110" text-anchor="middle" class="dg-sub-focal">TLS &amp; host rules</text>
      <rect x="368" y="64" width="120" height="64" rx="6" class="dg-mask"/>
      <rect x="368" y="64" width="120" height="64" rx="6" class="dg-node"/>
      <text x="428" y="92" text-anchor="middle" class="dg-name">Service</text>
      <text x="428" y="110" text-anchor="middle" class="dg-sub">hello-web:80</text>
      <rect x="532" y="64" width="92" height="64" rx="6" class="dg-mask"/>
      <rect x="532" y="64" width="92" height="64" rx="6" class="dg-node"/>
      <text x="578" y="92" text-anchor="middle" class="dg-name">Pod</text>
      <text x="578" y="110" text-anchor="middle" class="dg-sub">nginx :80</text>
      <line x1="20" y1="176" x2="640" y2="176" class="dg-rule"/>
      <rect x="20" y="188" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="40" y="197" class="dg-legend">Focal: public entry point (Gateway API / Ingress)</text>
      <text x="640" y="197" text-anchor="end" class="dg-callout">One public load balancer can front dozens of Services.</text>
    </svg>
  </div>
  <figcaption><strong>Clean division of duties.</strong> The Gateway handles public DNS names and TLS certificates; the Service tracks internal Ready Pods; Pods stay disposable.</figcaption>
</figure>

---

## Zero-downtime rollouts and instant rollbacks

Now you can see *why* Kubernetes puts a **ReplicaSet** between a **Deployment** and its **Pods**.

When you update your Deployment's container image from `v1` to `v2`, the Deployment does not kill all three `v1` Pods at once. It creates a **second ReplicaSet (`RS v2`)**, brings up a `v2` Pod, waits for its `readinessProbe` to succeed, and only then scales `RS v1` down by one—repeating until `RS v2` holds all three copies:

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 10 · Rolling update</p>
    <p class="diagram-heading">Two ReplicaSets make rollouts gradual and rollbacks instant</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 300" role="img" aria-labelledby="k10-rolling-update-title k10-rolling-update-desc">
      <title id="k10-rolling-update-title">Rolling update shifting Pods from ReplicaSet v1 to ReplicaSet v2</title>
      <desc id="k10-rolling-update-desc">Under one unchanging Service selector app=hello-web, Before has three Pods in ReplicaSet v1; focal Rolling stage runs two v1 Pods alongside one Ready v2 Pod; Complete runs three v2 Pods while keeping ReplicaSet v1 at zero for instant rollback.</desc>
      <defs>
        <pattern id="k10-dots" width="22" height="22" patternUnits="userSpaceOnUse">
          <circle cx="1" cy="1" r="0.85" class="dg-dot"/>
        </pattern>
      </defs>
      <rect width="660" height="300" class="dg-bg"/>
      <rect width="660" height="300" fill="url(#k10-dots)" opacity="0.55"/>
      <rect x="20" y="20" width="620" height="36" rx="4" class="dg-node-muted"/>
      <text x="330" y="42" text-anchor="middle" class="dg-name">Service · hello-web:80 (selector app=hello-web stays unchanged)</text>
      <rect x="20" y="72" width="192" height="172" rx="8" class="dg-zone"/>
      <text x="116" y="94" text-anchor="middle" class="dg-tag">01 · BEFORE</text>
      <rect x="36" y="108" width="160" height="60" rx="6" class="dg-node"/>
      <text x="116" y="130" text-anchor="middle" class="dg-name">ReplicaSet v1 (3)</text>
      <text x="116" y="150" text-anchor="middle" class="dg-sub">[v1] · [v1] · [v1]</text>
      <rect x="36" y="176" width="160" height="52" rx="6" class="dg-ghost"/>
      <text x="116" y="206" text-anchor="middle" class="dg-sub">ReplicaSet v2 not created</text>
      <rect x="234" y="72" width="192" height="172" rx="8" class="dg-zone"/>
      <text x="330" y="94" text-anchor="middle" class="dg-tag-focal">02 · ROLLING</text>
      <rect x="250" y="108" width="160" height="60" rx="6" class="dg-node"/>
      <text x="330" y="130" text-anchor="middle" class="dg-name">ReplicaSet v1 (2)</text>
      <text x="330" y="150" text-anchor="middle" class="dg-sub">[v1] · [v1]</text>
      <rect x="250" y="176" width="160" height="52" rx="6" class="dg-focal"/>
      <text x="330" y="198" text-anchor="middle" class="dg-name-focal">ReplicaSet v2 (1)</text>
      <text x="330" y="216" text-anchor="middle" class="dg-sub-focal">[v2 Ready] joins Service</text>
      <rect x="448" y="72" width="192" height="172" rx="8" class="dg-zone"/>
      <text x="544" y="94" text-anchor="middle" class="dg-tag">03 · COMPLETE</text>
      <rect x="464" y="108" width="160" height="60" rx="6" class="dg-ghost"/>
      <text x="544" y="130" text-anchor="middle" class="dg-name">ReplicaSet v1 (0)</text>
      <text x="544" y="150" text-anchor="middle" class="dg-sub">kept for rollback</text>
      <rect x="464" y="176" width="160" height="52" rx="6" class="dg-node"/>
      <text x="544" y="198" text-anchor="middle" class="dg-name">ReplicaSet v2 (3)</text>
      <text x="544" y="216" text-anchor="middle" class="dg-sub">[v2] · [v2] · [v2]</text>
      <line x1="20" y1="260" x2="640" y2="260" class="dg-rule"/>
      <rect x="20" y="272" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="40" y="281" class="dg-legend">Focal: new Pod verified Ready before old Pod stops</text>
      <text x="640" y="281" text-anchor="end" class="dg-callout">If v2 never passes readiness, rollout halts safely.</text>
    </svg>
  </div>
  <figcaption><strong>Why rollbacks are fast.</strong> Notice in column 03 that <code>ReplicaSet v1</code> isn't deleted—it sits at <code>0</code> replicas holding the exact previous template, ready for <code>kubectl rollout undo</code>.</figcaption>
</figure>

<details class="article-example">
<summary>Hands-on lab: watch Kubernetes replace a deleted Pod in real time</summary>

On any disposable practice cluster (for example a local one-node [kind](https://kind.sigs.k8s.io/docs/user/quick-start/) cluster—verify `kubectl config current-context` first), save this manifest as `hello-web.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: hello-web
spec:
  replicas: 3
  selector:
    matchLabels:
      app: hello-web
  template:
    metadata:
      labels:
        app: hello-web
    spec:
      containers:
        - name: web
          image: docker.io/library/nginx:stable-alpine
          ports:
            - name: http
              containerPort: 80
          readinessProbe:
            httpGet:
              path: /
              port: http
---
apiVersion: v1
kind: Service
metadata:
  name: hello-web
spec:
  selector:
    app: hello-web
  ports:
    - port: 80
      targetPort: http
```

Apply the desired state, delete one Pod, and watch the ReplicaSet reconcile back to three:

```sh
kubectl apply -f hello-web.yaml
kubectl rollout status deployment/hello-web
kubectl get pods -l app=hello-web -o wide

# Delete one Pod by name from the list above:
kubectl delete pod POD_NAME
kubectl get pods -l app=hello-web
```

To inspect the running welcome page locally, run `kubectl port-forward service/hello-web 8080:80` and open `http://127.0.0.1:8080`. Clean up afterwards with `kubectl delete -f hello-web.yaml`.

</details>

---

## Config, state, and knowing when NOT to use Kubernetes

Two final rules keep teams out of trouble once they move past `hello-web`:

1. **Keep configuration and durable data outside Pods.** Because Pods are cattle that can be replaced on any node, inject environment settings via **`ConfigMap`** and credentials via **`Secret`**, and store durable files or databases on **`PersistentVolume`s** (or managed databases outside the cluster).
2. **Use Kubernetes only when its cluster guarantees earn their keep.** Kubernetes gives you tremendous leverage when running multi-node web backends, API platforms, CI runners, or cloud simulation farms. On a **single VPS** or a **single onboard robot computer** wired directly to `/dev/ttyUSB0` and a depth camera—where "rescheduling onto another machine" makes no physical sense—running `systemd` + Docker Compose or Podman with Ansible is dramatically simpler to debug at 2 a.m. (See [Deploying ROS in Production](/writing/ros-production-deployment/) and [Scaling Robot Fleets](/writing/scaling-robot-fleets/) for how edge fleets solve that problem instead.)

---

## Frequently asked questions

### Does Kubernetes replace Docker or Podman?

No. Docker and Podman build OCI images and run containers on a single machine. Kubernetes coordinates a cluster of machines, deciding which node runs each Pod and calling a low-level container runtime such as containerd or CRI-O on each worker node to start the actual Linux containers.

### What are the Kubernetes control plane and worker node components?

The control plane holds kube-apiserver (the cluster front door), etcd (the state database), kube-scheduler (which picks a node for each Pod), kube-controller-manager (which runs reconciliation loops), and optionally cloud-controller-manager. Every worker node runs kubelet (the node agent), a container runtime (containerd or CRI-O), and kube-proxy with a CNI network plugin.

### Why does Kubernetes schedule Pods instead of individual containers?

A Pod is a thin wrapper that gives one or more tightly coupled containers a shared Linux network namespace (one IP address and localhost) and optional shared storage volumes, while keeping each container's filesystem separate. Most Pods run a single container, with an optional helper sidecar when needed.

### What is the difference between a Deployment and a Service in Kubernetes?

A Deployment manages desired replica count and rolling version updates through ReplicaSets, replacing missing Pods when nodes fail. A Service provides one stable virtual IP and DNS name, routing traffic only to Pods that match its label selector and pass their readiness checks.

### When do you actually need Kubernetes—and when is it overkill?

Kubernetes shines when you run stateless or distributed services across multiple machines and need automated placement, cross-node failover, service discovery, and rolling releases. For a single server or a single onboard robot computer tied to local sensors, systemd with Docker Compose or Podman is far simpler to operate.

---

## Debugging from first principles

Whenever something breaks in Kubernetes, walk the exact chain you now know from top to bottom:

1. **Traffic not arriving?** Check the **Gateway** and **Service** (`kubectl get svc,endpointslices`): does the Service selector match any **Ready** Pods?
2. **Wrong number of Pods?** Check the **Deployment** and **ReplicaSet** (`kubectl describe deploy`): is `kube-scheduler` waiting for node CPU/RAM?
3. **Pod stuck or crashing?** Follow `kubelet` onto the **Worker Node** (`kubectl describe pod`, `kubectl logs --previous`): did the image pull fail, did `readinessProbe` fail, or did Linux's `cgroup` OOM killer (`Exit 137` from [Part 1](/writing/linux-containers-from-scratch/)) terminate the process?

Different layers, zero magic—all the way down to a Linux process calling a kernel.
