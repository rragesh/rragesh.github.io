---
title: "What Is Kubernetes? From One Container to a Cluster"
seoTitle: What Is Kubernetes? How It Works
description: Learn Kubernetes from scratch with an illustrated web server example. See how Pods, Deployments, Services, and the control plane work together in a cluster.
summary: Part 2 of 2. Follow one web server through Pods, Deployments, Services, and a replacement you can watch.
group: container-fundamentals
author: Ragesh Ramachandran
order: 8
---

**Kubernetes** runs containerized applications across a group of machines and keeps them close to the state you ask for. You describe the app and how many copies should be running; Kubernetes decides where to put them and replaces missing copies when it has room to do so.

In [part 1, Linux containers from scratch](/writing/linux-containers-from-scratch/), we used Nginx to see what happens when one program runs in a container. Now imagine three copies of that web server. If a copy disappears, which machine starts the replacement? And how does a browser find it when the address changes? Those two questions explain much of Kubernetes.

## What is a Kubernetes cluster?

A **node** is a machine, physical or virtual. A Kubernetes **cluster** is the control plane and the nodes it manages. **Worker nodes** run your applications. The **control plane** accepts requests, records what should exist, and coordinates the work. Both roles can share a machine in a local learning cluster.

<figure class="concept-diagram">
  <div class="diagram-canvas">
    <svg viewBox="0 0 320 208" role="img" aria-labelledby="cluster-overview-title cluster-overview-desc">
      <title id="cluster-overview-title">Control plane and worker nodes</title>
      <desc id="cluster-overview-desc">One control plane coordinates a cluster with two example workers; worker A runs two web Pods while worker B runs one.</desc>
      <defs><marker id="cluster-overview-arrow" markerWidth="6" markerHeight="6" refX="8" refY="4" viewBox="0 0 8 8" orient="auto"><path class="diagram-arrowhead" d="M0 0L8 4L0 8Z"/></marker></defs>
      <g class="diagram-line" marker-end="url(#cluster-overview-arrow)">
        <path d="M84 68V100"/>
        <path d="M236 68V100"/>
      </g>
      <rect x="16" y="16" width="288" height="52" rx="6" class="diagram-focus"/>
      <text x="28" y="38">Control plane</text>
      <text x="28" y="56" class="diagram-note">Records the plan, coordinates work</text>
      <rect x="16" y="100" width="136" height="92" rx="6" class="diagram-panel"/>
      <rect x="168" y="100" width="136" height="92" rx="6" class="diagram-panel"/>
      <text x="28" y="124" class="diagram-tag">WORKER A</text>
      <text x="180" y="124" class="diagram-tag">WORKER B</text>
      <rect x="24" y="140" width="56" height="32" rx="4" class="diagram-node"/>
      <rect x="88" y="140" width="56" height="32" rx="4" class="diagram-node"/>
      <rect x="176" y="140" width="56" height="32" rx="4" class="diagram-node"/>
      <g text-anchor="middle">
        <text x="52" y="161" class="diagram-note">Pod A</text>
        <text x="116" y="161" class="diagram-note">Pod B</text>
        <text x="204" y="161" class="diagram-note">Pod C</text>
      </g>
    </svg>
  </div>
  <figcaption><strong>One cluster, two jobs.</strong> The control plane coordinates placement. The workers run the web server copies.</figcaption>
</figure>

Kubernetes still needs a container runtime on each worker, such as `containerd` or `CRI-O`. The worker's Kubernetes agent, the **kubelet**, asks that runtime to start containers using the Linux mechanisms from part 1. An image built with Docker or Podman can run here without installing either tool on the workers.

## What is a Pod?

Kubernetes puts your web server in a **Pod**, then assigns the whole Pod to a node. Most Pods you'll start with have one container. You can add a tightly coupled helper in the same Pod, often called a **sidecar**. Containers in the same Pod share its IP address and can talk over `localhost`. They can also share a volume when both are configured to mount it. They still have their own image filesystems.

<figure class="concept-diagram">
  <div class="diagram-canvas">
    <svg viewBox="0 0 320 196" role="img" aria-labelledby="pod-anatomy-title pod-anatomy-desc">
      <title id="pod-anatomy-title">Containers inside one Pod</title>
      <desc id="pod-anatomy-desc">A web container and an optional helper each have their own image files, and both share the Pod's IP address and localhost.</desc>
      <rect x="16" y="16" width="288" height="164" rx="8" class="diagram-panel"/>
      <text x="28" y="40" class="diagram-tag">ONE POD ON ONE NODE</text>
      <rect x="28" y="52" width="124" height="64" rx="6" class="diagram-node"/>
      <rect x="168" y="52" width="124" height="64" rx="6" class="diagram-ghost"/>
      <text x="40" y="78">Web container</text>
      <text x="40" y="98" class="diagram-note">Nginx image</text>
      <text x="180" y="78">Helper</text>
      <text x="180" y="98" class="diagram-note">Optional</text>
      <path d="M90 116V132M230 116V132" class="diagram-line"/>
      <rect x="28" y="132" width="264" height="36" rx="4" class="diagram-focus"/>
      <text x="40" y="155">Shared IP and localhost</text>
    </svg>
  </div>
  <figcaption><strong>The Pod is the shared address.</strong> A second container is optional. If you add one, it can talk to Nginx at <code>localhost:80</code> within that Pod.</figcaption>
</figure>

Three copies of the web server means three Pods, each with its own web server container. Putting all three servers in one Pod would share a network: they'd try to bind to the same port. And if that one Pod disappeared, you'd lose all three copies at once.

## How does a Deployment keep copies running?

You could ask Kubernetes for a bare Pod. For this web server, you want a standing instruction like “keep three copies of this Pod template running.” That instruction goes in a **Deployment**. The template describes what each Pod should contain, including the container image. A Deployment manages a **ReplicaSet**, which is responsible for creating or deleting Pods to match its requested number of copies.

<figure class="concept-diagram">
  <div class="diagram-canvas">
    <svg viewBox="0 0 320 252" role="img" aria-labelledby="deployment-tree-title deployment-tree-desc">
      <title id="deployment-tree-title">A Deployment manages Pods through a ReplicaSet</title>
      <desc id="deployment-tree-desc">The hello-web Deployment describes the app and manages a ReplicaSet; the ReplicaSet maintains three Pods from the same template.</desc>
      <defs><marker id="deployment-tree-arrow" markerWidth="6" markerHeight="6" refX="8" refY="4" viewBox="0 0 8 8" orient="auto"><path class="diagram-arrowhead" d="M0 0L8 4L0 8Z"/></marker></defs>
      <g class="diagram-line" marker-end="url(#deployment-tree-arrow)">
        <path d="M160 68V96"/>
        <path d="M110 148V164Q110 172 102 172H64Q56 172 56 180V196"/>
        <path d="M160 148V196"/>
        <path d="M210 148V164Q210 172 218 172H256Q264 172 264 180V196"/>
      </g>
      <rect x="60" y="16" width="200" height="52" rx="6" class="diagram-focus"/>
      <rect x="60" y="96" width="200" height="52" rx="6" class="diagram-node"/>
      <rect x="16" y="196" width="80" height="40" rx="6" class="diagram-node"/>
      <rect x="120" y="196" width="80" height="40" rx="6" class="diagram-node"/>
      <rect x="224" y="196" width="80" height="40" rx="6" class="diagram-node"/>
      <g text-anchor="middle">
        <text x="160" y="38">Deployment</text>
        <text x="160" y="56" class="diagram-note">Defines the Pod template</text>
        <text x="160" y="118">ReplicaSet</text>
        <text x="160" y="136" class="diagram-note">Keeps the Pod count</text>
        <text x="56" y="221">Pod A</text>
        <text x="160" y="221">Pod B</text>
        <text x="264" y="221">Pod C</text>
      </g>
    </svg>
  </div>
  <figcaption><strong>The Deployment owns the plan.</strong> Its ReplicaSet keeps the right number of Pods for that version of the app.</figcaption>
</figure>

The number you ask for is the **desired state**. The Pods that actually exist are the observed state. A **controller** keeps comparing the two and takes action when they differ. That repeated process is called **reconciliation**. If you delete a Pod, the ReplicaSet makes a new one to fill the gap. It doesn't bring back the old Pod's identity, IP, or local writes.

<figure class="concept-diagram">
  <div class="diagram-canvas">
    <svg viewBox="0 0 320 172" role="img" aria-labelledby="reconciliation-title reconciliation-desc">
      <title id="reconciliation-title">Replacing a missing Pod</title>
      <desc id="reconciliation-desc">The target stays at three Pods; deleting one leaves two, and the ReplicaSet creates a new Pod to return the actual count to three.</desc>
      <rect x="16" y="16" width="288" height="36" rx="4" class="diagram-panel"/>
      <text x="28" y="39">Desired state: 3 Pods</text>
      <rect x="16" y="84" width="288" height="8" rx="4" class="diagram-panel"/>
      <circle cx="64" cy="88" r="17" class="diagram-node"/>
      <circle cx="160" cy="88" r="17" class="diagram-ghost"/>
      <circle cx="256" cy="88" r="17" class="diagram-focus"/>
      <g text-anchor="middle">
        <text x="64" y="93">3</text>
        <text x="160" y="93">2</text>
        <text x="256" y="93">3</text>
        <text x="64" y="130">Match</text>
        <text x="160" y="130">One deleted</text>
        <text x="256" y="130">Back to 3</text>
        <text x="64" y="150" class="diagram-note">A · B · C</text>
        <text x="160" y="150" class="diagram-note">A · C</text>
        <text x="256" y="150" class="diagram-note">A · C · D (new)</text>
      </g>
    </svg>
  </div>
  <figcaption><strong>The request stays at three.</strong> Pod B is gone; Pod D fills the vacancy. The same comparison continues after the count matches again.</figcaption>
</figure>

Replacements take time and need a suitable node with enough capacity. Three copies also don't guarantee three different machines. Kubernetes can place multiple Pods on the same node unless you ask it to spread them out.

### Who does what when you apply a file?

`kubectl` is the command-line client. When you apply a file, it sends the desired configuration to the **API server**, the front door to the cluster. The control plane stores cluster state in **etcd**, its database. Controllers work through the API to create objects. The **scheduler** picks a suitable node for each unscheduled Pod. On that node, the **kubelet** asks the container runtime to start the containers.

<figure class="concept-diagram">
  <div class="diagram-canvas">
    <svg viewBox="0 0 320 224" role="img" aria-labelledby="apply-flow-title apply-flow-desc">
      <title id="apply-flow-title">From an API request to a running container</title>
      <desc id="apply-flow-desc">Kubectl sends the configuration, the API server records it, controllers create Pods and the scheduler assigns a node, then the kubelet asks the runtime to start containers.</desc>
      <rect x="26" y="36" width="12" height="152" rx="4" class="diagram-panel"/>
      <circle cx="32" cy="36" r="16" class="diagram-node"/>
      <circle cx="32" cy="88" r="16" class="diagram-focus"/>
      <circle cx="32" cy="140" r="16" class="diagram-node"/>
      <circle cx="32" cy="192" r="16" class="diagram-node"/>
      <g text-anchor="middle">
        <text x="32" y="41" class="diagram-tag">01</text>
        <text x="32" y="93" class="diagram-tag">02</text>
        <text x="32" y="145" class="diagram-tag">03</text>
        <text x="32" y="197" class="diagram-tag">04</text>
      </g>
      <text x="64" y="33">You send the configuration</text>
      <text x="64" y="51" class="diagram-note">kubectl sends it to the API server</text>
      <text x="64" y="85">The cluster records the request</text>
      <text x="64" y="103" class="diagram-note">The API server stores the state in etcd</text>
      <text x="64" y="137">Pods get created and placed</text>
      <text x="64" y="155" class="diagram-note">Controllers create; the scheduler places</text>
      <text x="64" y="189">The node starts the containers</text>
      <text x="64" y="207" class="diagram-note">The kubelet tells the runtime what to run</text>
    </svg>
  </div>
  <figcaption><strong>A request travels through several roles.</strong> The scheduler picks a node. The kubelet and the node's runtime start the processes.</figcaption>
</figure>

## How does a Service give clients one address?

If a client connects directly to one Pod's IP, a replacement can leave the client pointing at an address that no longer exists. A [**Service**](https://kubernetes.io/docs/concepts/services-networking/service/) gives clients a stable name and address inside the cluster. A Service uses a **selector** to find Pods with matching **labels**, which are key–value tags. Here the tag is `app: hello-web`. As Pods come and go, the Service can keep directing traffic to available, matching Pods.

<figure class="concept-diagram">
  <div class="diagram-canvas">
    <svg viewBox="0 0 320 244" role="img" aria-labelledby="service-path-title service-path-desc">
      <title id="service-path-title">One Service address for three Pods</title>
      <desc id="service-path-desc">A client inside the cluster uses hello-web on port 80, and the Service routes to ready Pods labelled app equals hello-web.</desc>
      <defs><marker id="service-path-arrow" markerWidth="6" markerHeight="6" refX="8" refY="4" viewBox="0 0 8 8" orient="auto"><path class="diagram-arrowhead" d="M0 0L8 4L0 8Z"/></marker></defs>
      <g class="diagram-line" marker-end="url(#service-path-arrow)">
        <path d="M160 48V76"/>
        <path d="M110 132V146Q110 154 102 154H64Q56 154 56 162V180"/>
        <path d="M160 132V180"/>
        <path d="M210 132V146Q210 154 218 154H256Q264 154 264 162V180"/>
      </g>
      <rect x="84" y="16" width="152" height="32" rx="4" class="diagram-node"/>
      <rect x="60" y="76" width="200" height="56" rx="6" class="diagram-focus"/>
      <rect x="16" y="180" width="80" height="32" rx="4" class="diagram-node"/>
      <rect x="120" y="180" width="80" height="32" rx="4" class="diagram-node"/>
      <rect x="224" y="180" width="80" height="32" rx="4" class="diagram-node"/>
      <g text-anchor="middle">
        <text x="160" y="37">Client Pod</text>
        <text x="160" y="99">Service · hello-web:80</text>
        <text x="160" y="118" class="diagram-mono">selects app=hello-web</text>
        <text x="56" y="201">Pod A</text>
        <text x="160" y="201">Pod B</text>
        <text x="264" y="201">Pod C</text>
        <text x="160" y="232" class="diagram-note">Ready Pods with the matching label</text>
      </g>
    </svg>
  </div>
  <figcaption><strong>Clients use the Service name.</strong> The possible destinations can change as Pods are added, replaced, or become unready.</figcaption>
</figure>

The Deployment manages copies. The Service directs traffic. An ordinary internal Service is reachable inside the cluster; publishing the app outside it is a separate decision.

## What happens when the image changes?

Updating the Pod template, for example by changing its image tag, starts a **rollout**. By default, the Deployment replaces the old Pods gradually. It uses a new ReplicaSet for the new template and scales the old one down as new Pods become available. The Service can keep the same name and selector because Pods from both versions carry the same app label.

<figure class="concept-diagram">
  <div class="diagram-canvas">
    <svg viewBox="0 0 320 200" role="img" aria-labelledby="rolling-update-title rolling-update-desc">
      <title id="rolling-update-title">Three snapshots from a rolling update</title>
      <desc id="rolling-update-desc">Three version 1 Pods are replaced gradually: a middle snapshot has two version 1 Pods and one version 2 Pod; the final snapshot has three version 2 Pods.</desc>
      <rect x="16" y="16" width="288" height="36" rx="4" class="diagram-panel"/>
      <text x="28" y="39">Service stays at hello-web:80</text>
      <path d="M16 104H304M16 144H304" class="diagram-line"/>
      <text x="16" y="89">Before</text>
      <text x="16" y="129">During</text>
      <text x="16" y="169">After</text>
      <g class="diagram-node">
        <rect x="128" y="68" width="48" height="28" rx="4"/>
        <rect x="192" y="68" width="48" height="28" rx="4"/>
        <rect x="256" y="68" width="48" height="28" rx="4"/>
        <rect x="128" y="108" width="48" height="28" rx="4"/>
        <rect x="192" y="108" width="48" height="28" rx="4"/>
      </g>
      <rect x="256" y="108" width="48" height="28" rx="4" class="diagram-focus"/>
      <g class="diagram-panel">
        <rect x="128" y="148" width="48" height="28" rx="4"/>
        <rect x="192" y="148" width="48" height="28" rx="4"/>
        <rect x="256" y="148" width="48" height="28" rx="4"/>
      </g>
      <g text-anchor="middle" class="diagram-mono">
        <text x="152" y="87">v1</text><text x="216" y="87">v1</text><text x="280" y="87">v1</text>
        <text x="152" y="127">v1</text><text x="216" y="127">v1</text><text x="280" y="127">v2</text>
        <text x="152" y="167">v2</text><text x="216" y="167">v2</text><text x="280" y="167">v2</text>
      </g>
    </svg>
  </div>
  <figcaption><strong>Replace the Pods, keep the address.</strong> These are snapshots of ready Pods, not every step. Old and new versions can briefly serve traffic together.</figcaption>
</figure>

For a stateless web server, this is a useful starting point. It doesn't automatically preserve files stored inside a replaced Pod, restore your database, or fix a broken release. Those require decisions about storage, backups, and how you know a new version is ready to take requests.

## Read Kubernetes problems one layer at a time

If your browser can't reach the page, start with the **Service**: does its selector match any ready Pods? If there are only two Pods and you asked for three, start with the **Deployment** and its ReplicaSets. If a Pod exists but its server never starts, follow the **Pod** to the node and find out whether the runtime could start its container. Each object answers a different question. That's the map to keep when the commands and tools change.

A restart and a replacement are different. The kubelet can restart a failed container inside the same Pod. When the entire Pod is deleted, the ReplicaSet creates a new Pod that can land on a different node. Clients can keep using the Service through either change, though availability still depends on having enough ready copies.

On one machine, a service manager can often restart a web server for you. The extra value of Kubernetes is that the desired state belongs to the cluster, so a replacement doesn't have to go back to the same machine. That flexibility comes with a cost: someone has to run the cluster and keep its network and nodes healthy. For a robot process tied to a specific camera or motor controller, moving it to another machine may not help. That's a different problem from keeping three interchangeable web servers available.

<details class="article-example">
<summary>Optional experiment: observe a Pod being replaced</summary>

Use `kubectl` on a disposable practice cluster; a local one-node cluster such as [kind](https://kind.sigs.k8s.io/docs/user/quick-start/) is enough. Check `kubectl config current-context` before applying changes. Save this as `hello-web.yaml`. The Deployment labels each Pod `app: hello-web`, and the Service selects that label. The name `http` refers to Nginx's port `80`. The readiness probe checks `/` to see whether the server can take requests.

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

Apply the file and wait for three copies:

```sh
kubectl apply -f hello-web.yaml
kubectl rollout status deployment/hello-web
kubectl get pods -l app=hello-web -o wide
```

Delete one Pod from the list and read the new list:

```sh
kubectl delete pod POD_NAME
kubectl get pods -l app=hello-web -w
```

Replace `POD_NAME` with a name you see. The missing Pod is replaced by one with a different name; it might be ready by the time the watch starts. Press `Ctrl+C` to leave the watch. If you want to open the app, run `kubectl port-forward service/hello-web 8080:80`, then open `http://localhost:8080`. This test reaches a single Pod behind the Service. Stop the tunnel with `Ctrl+C` and remove the practice objects with `kubectl delete -f hello-web.yaml`.

</details>

For the next level of detail, see the Kubernetes docs on [cluster architecture](https://kubernetes.io/docs/concepts/architecture/), [Pods](https://kubernetes.io/docs/concepts/workloads/pods/), and [Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/).
