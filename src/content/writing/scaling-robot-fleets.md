---
title: 'Scaling Robot Fleets: What Breaks at 1, 10, 100, and 1,000'
seoTitle: 'Scaling Robot Fleets: What Breaks at 1, 10, 100, and 1,000'
description: 'What breaks as a robot fleet grows through 1, 10, 100, and 1,000 units: failure modes, readiness signals, and what to invest in next at every stage.'
summary: Failure modes, readiness signals, and what to invest in next at each fleet stage.
group: shipping-and-fleets
author: Ragesh Ramachandran
order: 4
mediumSources:
- https://rragesh.medium.com/scaling-robots-from-zero-what-breaks-at-1-10-100-and-1-000-2139a13a9507
---

The first robot is a science project.

The tenth robot is a product.

The hundredth robot is an operations company.

The thousandth robot is a logistics business that also writes software.

When I started in robotics, I thought scaling meant building more robots. It doesn't. Every time the fleet grows by roughly an order of magnitude, the hard problem changes. And the habits that helped you survive one stage are usually what hurt you at the next.

I have seen each of these stages up close:

- leading a student planetary rover team at university;
- building and deploying ROS 2 robot fleets in factories with industry partners at Fraunhofer IPA;
- founding Robotair and working with robotics startups across Europe and India;
- leading Robotics DevOps and delivery infrastructure for **more than 1,500 production robots** at NODE Robotics.

This guide adapts my [Scaling Robots From Zero](https://rragesh.medium.com/scaling-robots-from-zero-what-breaks-at-1-10-100-and-1-000-2139a13a9507) essay into a practical planning reference. Treat **1, 10, 100, and 1,000** as **planning heuristics**, not exact thresholds. If your robot carries three onboard computers and operates in regulated factories, the "100-robot" problems can hit at 25 units. For simpler indoor sensors, they might wait until 200. Only the 1,500-robot notes below come from measured fleet results; the stage numbers are a map for spotting trouble before it arrives.

> *Credit where due:* this piece was inspired by Joe Harris's article for Alloy, [*How to deploy your first 1,000 robots*](https://www.usealloy.ai/post/how-to-deploy-your-first-1000-robots), which covers support teams, robot data, and learning from failures. I'm not connected to Alloy. Here, I look at the journey from the software delivery and fleet operations side.

---

## Stage-by-stage map: what breaks, readiness signals, and next investment

One rule comes back at every step:

> **Most of the time, what breaks is not the robot. It's a habit that worked fine at the previous stage.**

Take logging into a robot over SSH to fix something by hand. With 1 robot, it's a superpower. With 10 robots, they slowly drift apart. With 100 robots, it's an outage waiting to happen. With 1,000 robots, it's impossible.

| Heuristic stage | What breaks first | Readiness signal to move up | Next investment to make |
| --- | --- | --- | --- |
| **0 → 1** *(Prototype in a real environment)* | Nobody knows what code or YAML is on the robot; failures aren't recorded; only one builder can fix it. | The robot completes its real job repeatedly while someone watches hands-off, and a second teammate can rebuild it from a clean disk. | Put code, configs, and environment setup in Git; script clean provisioning; record rosbags/MCAPs; build a basic deployment pipeline. |
| **1 → 10** *(First customer pilots and sites)* | Robots drift apart across sites; site Wi-Fi and firewalls break ROS 2 discovery; updates miss a unit; logs fill the disk and vanish. | Someone who didn't build the robot can bring up a new site from your checklist, and you can see every robot's running version from your desk. | Staged cohort rollouts, automated health checks and rollback, layered CI/bench testing, outbound VPN access, and first-line support runbooks. |
| **10 → 100** *(Commercial rollout across customers)* | Fleet-wide pushes break everyone at once; power cuts leave updates half-done; hardware × software combinations explode; core devs drown in support. | A full-fleet release happens on a normal afternoon, failed updates revert automatically without a site visit, and support resolves most tickets without core devs. | Factory zero-touch provisioning, a single fleet inventory, data retention and cloud/on-prem cost controls, OS/hardware EOL roadmaps, and routine SBOM/security workflows. |
| **100 → 1,000+** *(Fleet operations and unit economics)* | Support headcount scales linearly with robots; 1-in-1,000 edge cases (worn SSDs, expired certs, clock drift) happen daily; cloud bills eat margin; old OS/ROS versions age out. | Adding 100 more robots doesn't require proportional hiring, releases are routine, infra cost per robot stays predictable, and fixed bugs stay fixed. | Continuous fleet-wide failure learning, automated ticket triage, multi-year OS/BSP migration tooling, and formal compliance evidence. |

For the hands-on mechanics of packaging, health checks, and rolling back a ROS 2 release, see [Deploying ROS in Production: From CI to Rollback](/writing/ros-production-deployment/). Below is what each stage feels like on the ground.

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 01 · Scaling stages</p>
    <p class="diagram-heading">Every 10× jump replaces the bottleneck you just solved</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 252" role="img" aria-labelledby="sf1-stage-bottlenecks-title sf1-stage-bottlenecks-desc">
      <title id="sf1-stage-bottlenecks-title">Four robot fleet scaling transitions from 0 to 1,000+ units</title>
      <desc id="sf1-stage-bottlenecks-desc">Four ordered scaling transitions: 0 to 1 solves repeatable rebuilds, 1 to 10 eliminates site drift, focal 10 to 100 makes OTA releases safe, and 100 to 1,000+ focuses on unit economics and automation.</desc>
      <defs>
        <pattern id="sf1-dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.85" class="dg-dot"/></pattern>
      </defs>
      <rect width="660" height="252" class="dg-bg"/>
      <rect width="660" height="252" fill="url(#sf1-dots)" opacity="0.55"/>
      <rect x="36" y="72" width="148" height="32" class="dg-zone"/>
      <rect x="184" y="72" width="148" height="32" class="dg-zone"/>
      <rect x="332" y="72" width="148" height="32" class="dg-focal"/>
      <rect x="480" y="72" width="148" height="32" class="dg-zone"/>
      <g text-anchor="middle">
        <text x="110" y="36" class="dg-tag">01</text><line x1="110" y1="44" x2="110" y2="64" class="dg-line"/>
        <text x="258" y="36" class="dg-tag">02</text><line x1="258" y1="44" x2="258" y2="64" class="dg-line"/>
        <text x="406" y="36" class="dg-tag-focal">03</text><line x1="406" y1="44" x2="406" y2="64" class="dg-line-accent"/>
        <text x="554" y="36" class="dg-tag">04</text><line x1="554" y1="44" x2="554" y2="64" class="dg-line"/>
      </g>
      <circle cx="110" cy="88" r="22" class="dg-mask"/><circle cx="110" cy="88" r="22" class="dg-node"/>
      <circle cx="258" cy="88" r="22" class="dg-mask"/><circle cx="258" cy="88" r="22" class="dg-node"/>
      <circle cx="406" cy="88" r="22" class="dg-mask"/><circle cx="406" cy="88" r="22" class="dg-focal"/>
      <circle cx="554" cy="88" r="22" class="dg-mask"/><circle cx="554" cy="88" r="22" class="dg-node"/>
      <g text-anchor="middle">
        <text x="110" y="92" class="dg-tag">0→1</text>
        <text x="258" y="92" class="dg-tag">1→10</text>
        <text x="406" y="92" class="dg-tag-focal">10→100</text>
        <text x="554" y="92" class="dg-tag">100→1K</text>
        <text x="110" y="138" class="dg-name">Prototype</text>
        <text x="110" y="156" class="dg-sub">everything in Git</text>
        <text x="110" y="172" class="dg-sub">clean disk rebuild</text>
        <text x="258" y="138" class="dg-name">First sites</text>
        <text x="258" y="156" class="dg-sub">Ansible setup</text>
        <text x="258" y="172" class="dg-sub">outbound VPN</text>
        <text x="406" y="138" class="dg-name-focal">Safe OTA</text>
        <text x="406" y="156" class="dg-sub-focal">canary rings</text>
        <text x="406" y="172" class="dg-sub-focal">auto rollback</text>
        <text x="554" y="138" class="dg-name">Unit economics</text>
        <text x="554" y="156" class="dg-sub">zero-touch factory</text>
        <text x="554" y="172" class="dg-sub">robots / engineer</text>
      </g>
      <line x1="20" y1="208" x2="640" y2="208" class="dg-rule"/>
      <circle cx="28" cy="226" r="6" class="dg-focal"/>
      <text x="42" y="230" class="dg-legend">Focal: where R&amp;D teams shift into release operations</text>
      <text x="640" y="230" text-anchor="end" class="dg-callout">Habits from stage N break stage N+1.</text>
    </svg>
  </div>
  <figcaption><strong>Heuristic milestones, not rigid counts.</strong> Regulated industrial hardware hits these walls earlier; simple indoor units hit them later.</figcaption>
</figure>

---

## 0 → 1: Get one robot to do one useful job

**The goal:** one robot doing one useful job, again and again, in a real place. Not in the lab. Not on a taped demo route.

At this stage, speed matters more than process. That's fine. The mistake is skipping five-minute habits that cost nothing today and save weeks later.

### What breaks

- **Nobody knows what is actually running on the robot.** On a multi-robot demo day early in my career, one of our three robots refused to move. Late the night before, I had tweaked a YAML file and updated a Python package directly on that robot and never committed it to Git. You don't need a fleet for configuration drift. One robot is enough.
- **You can't repeat the failure.** The robot did something strange at 3:00 pm. By 3:05, the evidence is gone because nothing was recording.
- **The robot is a pet.** It has a nickname, a personality, and dozens of undocumented fixes. Only one person knows how to bring it back to life.

### What to care about

1. **Put everything in Git, not just the code.** Include launch files, parameters, maps, calibration formats, and your environment definition (`Dockerfile` or `pixi.toml`).
2. **Make sure you can rebuild the robot from a blank computer.** Write one script or clear guide and time it. If rebuilding takes a week, that is your first scaling bug.
3. **Make the robot report what it is running.** Print the software version and Git commit SHA in startup logs and on any operator screen.
4. **Record every real run from day one.** Save a `rosbag2` / MCAP recording of real runs, even if you copy files off by hand at first, plus a short run log (date, place, what happened, what changed).
5. **Track hardware serials and part swaps.** Writing down what was replaced and when feels too early at robot one. It isn't.
6. **Build a simple safety and fault layer.** Emergency stop, watchdogs, and a basic fault handler when sensor data goes stale, battery drops, or a device disconnects.

**What not to do yet:** don't build a fleet manager, don't touch Kubernetes, don't split your code into twenty microservices, and don't write a custom OTA system.

**What to measure:** human interventions per operating hour, and time to rebuild the robot from scratch.

---

## 1 → 10: Make it work somewhere else, without you there

**The goal:** the robot works at a second site, then a fifth, without a senior engineer living out of a hotel nearby.

This is the pilot stage. Every factory we walked into at Fraunhofer IPA had different Wi-Fi, floors, lighting, and IT rules from our lab.

### What breaks

- **Robots drift apart.** Field engineers tune parameters on site to get through the day. Soon you have ten slightly different robots, and nobody knows which differences were intentional.
- **Customer networks surprise you.** Firewalls, VLANs, and multicast rules block ROS 2 DDS discovery that worked fine on the lab router.
- **Manual updates miss a unit.** Someone SSHes into nine robots, forgets robot 7, and nobody notices until robot 7 misbehaves two weeks later.
- **Remote access is a patchwork.** Shared passwords in Slack, open ports, or consumer screen-sharing tools that fail the first real customer IT review.
- **Logs vanish on disk.** The customer calls about yesterday's stop, and either the logs rotated away or a full disk crashed the stack.

### What to care about

1. **Provision robots with scripts, not by hand.** Use Ansible (or a reproducible image build) to take a clean machine to ready-to-run in one command. Any manual step will be forgotten on robot 8.
2. **Separate code, robot config, and site config.** Give every unit a structured identity (`<role>-<site>-<zone>-<id>`, never "Bob" or "Sparky").
3. **Ship versioned artifacts, never source code or `:latest`.** Build in CI, test, and push an image or package tied to a real version and digest. Pressing a button to deploy is fine; compiling over SSH is not. (See the [day-one startup CI/CD plan](/writing/robotics-startup-ci-cd/) if you are setting this up now.)
4. **Set up outbound remote access properly once.** Have the robot dial out over a VPN like WireGuard or Tailscale with per-robot credentials. Never ask customer IT to open inbound firewall ports.
5. **Upload logs and bag snippets automatically.** Rotate local logs so the disk can never fill, and push run summaries off the robot before someone calls.
6. **Write a site bring-up checklist and a field fix log.** Four lines per field bug (symptom, root cause, fix, and how to spot it next time) in a shared repo beats tribal memory every time.

**What to measure:** days to bring a new site live, and percentage of robots on the current release.

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 02 · Customer site connectivity</p>
    <p class="diagram-heading">Robots dial outbound; customer firewalls keep inbound ports closed</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 272" role="img" aria-labelledby="sf2-outbound-site-title sf2-outbound-site-desc">
      <title id="sf2-outbound-site-title">Outbound VPN and artifact pull across a customer factory firewall</title>
      <desc id="sf2-outbound-site-desc">Robots inside a customer factory initiate outbound WireGuard or Tailscale connections and pull versioned artifacts, while inbound connections are blocked at the customer firewall.</desc>
      <defs>
        <pattern id="sf2-dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.85" class="dg-dot"/></pattern>
        <marker id="sf2-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" class="dg-arrow-accent"/></marker>
        <marker id="sf2-arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" class="dg-arrow-link"/></marker>
      </defs>
      <rect width="660" height="272" class="dg-bg"/>
      <rect width="660" height="272" fill="url(#sf2-dots)" opacity="0.55"/>
      <rect x="20" y="20" width="248" height="196" rx="8" class="dg-zone"/>
      <rect x="32" y="24" width="136" height="12" rx="2" class="dg-mask"/>
      <text x="100" y="33" text-anchor="middle" class="dg-tag">CUSTOMER FACTORY</text>
      <rect x="392" y="20" width="248" height="196" rx="8" class="dg-zone"/>
      <rect x="404" y="24" width="128" height="12" rx="2" class="dg-mask"/>
      <text x="468" y="33" text-anchor="middle" class="dg-tag-focal">FLEET BACKEND</text>
      <line x1="328" y1="28" x2="328" y2="212" class="dg-line-dashed"/>
      <line x1="244" y1="80" x2="416" y2="80" class="dg-line-accent" marker-end="url(#sf2-arrow-accent)"/>
      <line x1="244" y1="164" x2="416" y2="164" class="dg-line-link" marker-end="url(#sf2-arrow-link)"/>
      <rect x="282" y="58" width="92" height="14" rx="2" class="dg-mask"/>
      <text x="328" y="68" text-anchor="middle" class="dg-edge-focal">OUTBOUND VPN</text>
      <rect x="282" y="142" width="92" height="14" rx="2" class="dg-mask"/>
      <text x="328" y="152" text-anchor="middle" class="dg-edge-link">HTTPS PULL/PUSH</text>
      <rect x="40" y="52" width="204" height="56" rx="6" class="dg-mask"/>
      <rect x="40" y="52" width="204" height="56" rx="6" class="dg-focal"/>
      <text x="142" y="76" text-anchor="middle" class="dg-name-focal">amr-siteA-z1-04</text>
      <text x="142" y="94" text-anchor="middle" class="dg-sub-focal">per-robot WireGuard key</text>
      <rect x="40" y="136" width="204" height="56" rx="6" class="dg-mask"/>
      <rect x="40" y="136" width="204" height="56" rx="6" class="dg-node"/>
      <text x="142" y="160" text-anchor="middle" class="dg-name">Log &amp; OTA agent</text>
      <text x="142" y="178" text-anchor="middle" class="dg-sub">rotates disk · pulls sha256</text>
      <rect x="416" y="52" width="204" height="56" rx="6" class="dg-mask"/>
      <rect x="416" y="52" width="204" height="56" rx="6" class="dg-node"/>
      <text x="518" y="76" text-anchor="middle" class="dg-name">VPN relay &amp; Ansible</text>
      <text x="518" y="94" text-anchor="middle" class="dg-sub">audited ops access</text>
      <rect x="416" y="136" width="204" height="56" rx="6" class="dg-mask"/>
      <rect x="416" y="136" width="204" height="56" rx="6" class="dg-link-box"/>
      <text x="518" y="160" text-anchor="middle" class="dg-name">Registry &amp; telemetry</text>
      <text x="518" y="178" text-anchor="middle" class="dg-sub">releases + run summaries</text>
      <line x1="20" y1="232" x2="640" y2="232" class="dg-rule"/>
      <line x1="20" y1="248" x2="44" y2="248" class="dg-line-accent" marker-end="url(#sf2-arrow-accent)"/>
      <text x="52" y="252" class="dg-legend">Focal: outbound-only tunnel</text>
      <text x="640" y="252" text-anchor="end" class="dg-callout">Passes enterprise IT security reviews cleanly.</text>
    </svg>
  </div>
  <figcaption><strong>Zero inbound firewall requests.</strong> Every connection originates from the robot using unique per-device credentials and a structured host ID.</figcaption>
</figure>

---

## 10 → 100: Make updates safe

**The goal:** ship updates across many customer sites regularly without breaking working robots or burning out the core engineering team.

Most of the teams I worked with through Robotair were right here. At this point, building the robot is no longer the main bottleneck. **Releasing software safely is.**

### What breaks

- **All-at-once pushes turn one bug into a fleet outage.** Rolling back by hand becomes a late-night emergency.
- **Updates fail halfway.** Power cuts out, Wi-Fi drops, or disk space runs short mid-pull, leaving a robot unbootable hundreds of kilometers away.
- **Hardware × software × site combinations explode.** "It passed on the lab robot" stops predicting field behavior.
- **Core engineers get buried in support.** Every strange field behavior escalates to the people who wrote perception or control, grinding feature work to a halt.
- **Unit tests are green while robots fail.** Timing, driver, and sensor regressions slip past pure software checks.
- **Customers spot outages before you do.** Your first alert is an angry phone call.

### What to care about

1. **Run releases on a real cadence and checklist.** Semantic versions, release notes, a named release owner, and a predictable schedule customers can trust.
2. **Roll out in rings.** Lab bench first, internal robots second, one friendly canary cohort third, full fleet last. Promote the same verified artifact at each step, with clear stop conditions.
3. **Automate health checks and rollback, and pull the plug on the bench.** Keep the previous release staged locally on the robot, verify ROS-level health after startup, and switch back automatically on failure. I walk through the exact Docker Compose pattern in [Deploying ROS in Production](/writing/ros-production-deployment/).
4. **Test in layers and turn every field bug into a regression test.** Unit tests, launch integration tests, recorded bag replay / simulation, and a real hardware bench. If a bug hit a customer once, add the check that catches it next time.
5. **See the whole fleet in one query.** Every robot reports heartbeat, active version, CPU, memory, disk, and key faults so you can answer *"which robots hit this error this week, and on what version?"* in seconds.
6. **Hire field/support engineering and write runbooks.** Put triage and documented fixes in front of your core R&D team.
7. **Lock down security basics and hardware retirement.** Per-robot keys, signed artifacts, scheduled OS patches, an SBOM per release, and an explicit rule for when older hardware revisions stop getting new features.

**What to measure:** the four [DORA delivery metrics](https://dora.dev/) adapted to robots (release frequency, lead time from commit to fleet, change failure rate, and time to restore service), plus the share of support tickets escalated to core engineers.

---

## 100 → 1,000+: Make it boring, and make it pay

**The goal:** grow the fleet without growing headcount and cloud bills at the same line slope.

At NODE Robotics, I led delivery infrastructure supporting **more than 1,500 production robots** across customer environments (over 100,000 software deliveries in total). At this scale, engineering and unit economics are the same conversation.

### What breaks

- **People become the ceiling.** Five manual minutes per robot is an hour at 10 robots; at 1,000 robots it is two full workweeks every single cycle. If each support engineer can't cover more robots over time, margins vanish.
- **One-in-a-thousand edge cases happen every day.** NVMe/SD wear after 18 months, drifting system clocks, expiring TLS certificates, and subtle kernel memory leaks stop being rare events. They become Tuesday morning work.
- **Cloud and data bills quietly eat margin.** Streaming raw cameras, LiDAR, and verbose logs from 1,000 robots gets expensive fast.
- **The fleet turns into a hardware and OS museum.** Four controller revisions, two Ubuntu releases, and an upcoming ROS end-of-life date turn an OS upgrade into a multi-month campaign, not a sprint ticket. (See [The Production Linux Stack for Robotics and Physical AI](/writing/production-linux-stack-robotics/) for how OS and update choices play out here.)
- **Factory output outpaces manual setup.** Production batches arrive faster than engineers can flash and register them by hand.
- **Regulation becomes continuous operations.** Under rules like the EU Cyber Resilience Act (incident reporting active since September 2026, full obligations December 2027) and the EU Machinery Regulation (January 2027), version tracking, vulnerability handling, and audit trails are ongoing requirements.

### What to care about (and what worked at 1,500+ robots)

1. **Zero-touch factory provisioning.** Robots leave manufacturing with unique identity, certificates, and base software flashed. On first boot they register, join the right cohort, and pull site config without an engineer touching them.
2. **One source-of-truth inventory.** Serial number, hardware revision, customer, site, active release, and config revision in one system shared by deployment, support, and finance.
3. **Infrastructure and data cost discipline.** Upload summaries always, heavy bags on trigger or request, and expire old data on schedule. On our 1,500+ robot fleet, moving to a **hybrid on-premises and cloud VPC architecture cut infrastructure costs by 50%** (a documented result from that deployment).
4. **Provisioning and delivery 100% as code.** Using Ansible and Terraform end to end let us run on-demand customer deployments while shipping **three software releases a month** across the fleet.
5. **Fleet-wide failure learning and tiered support.** Search fleet telemetry across all units before trying to reproduce a bug locally, fix it once, lock it in CI, and keep automated checks + L1/L2 support solving known issues before core engineers ever get paged.
6. **Visible delivery KPIs and multi-year EOL planning.** Putting DORA metrics and rollout health on a shared team dashboard turned release quality from opinions into facts. Track Ubuntu, ROS, and component end-of-life dates years ahead with an owner and budget.

**What to measure:** robots supported per operations/support person, infrastructure cost per robot per month, fleet availability, and repeat-incident rate.

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 03 · 1,000+ robot economics</p>
    <p class="diagram-heading">Stream lightweight health continuously; pull heavy bags on trigger</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 256" role="img" aria-labelledby="sf3-tiered-telemetry-title sf3-tiered-telemetry-desc">
      <title id="sf3-tiered-telemetry-title">Two-lane fleet telemetry architecture for unit economics</title>
      <desc id="sf3-tiered-telemetry-desc">Robots continuously stream small heartbeats, software versions, and fault codes to the central inventory, while large MCAP sensor recordings stay in a local ring buffer and upload only on fault trigger or operator request.</desc>
      <defs>
        <pattern id="sf3-dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.85" class="dg-dot"/></pattern>
        <marker id="sf3-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" class="dg-arrow"/></marker>
        <marker id="sf3-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" class="dg-arrow-accent"/></marker>
      </defs>
      <rect width="660" height="256" class="dg-bg"/>
      <rect width="660" height="256" fill="url(#sf3-dots)" opacity="0.55"/>
      <path d="M 192,92 H 236 Q 244,92 244,84 V 68 Q 244,60 252,60 H 388" class="dg-line-accent" marker-end="url(#sf3-arrow-accent)"/>
      <path d="M 192,132 H 236 Q 244,132 244,140 V 156 Q 244,164 252,164 H 388" class="dg-line-dashed" marker-end="url(#sf3-arrow)"/>
      <rect x="268" y="38" width="96" height="14" rx="2" class="dg-mask"/>
      <text x="316" y="48" text-anchor="middle" class="dg-edge-focal">ALWAYS · KB/MIN</text>
      <rect x="264" y="172" width="104" height="14" rx="2" class="dg-mask"/>
      <text x="316" y="182" text-anchor="middle" class="dg-edge">ON TRIGGER · GB</text>
      <rect x="20" y="72" width="172" height="80" rx="6" class="dg-mask"/>
      <rect x="20" y="72" width="172" height="80" rx="6" class="dg-node"/>
      <text x="106" y="100" text-anchor="middle" class="dg-name">1,500+ Robot Fleet</text>
      <text x="106" y="118" text-anchor="middle" class="dg-sub">local ring buffer</text>
      <text x="106" y="136" text-anchor="middle" class="dg-sub">+ edge health agent</text>
      <rect x="388" y="32" width="252" height="56" rx="6" class="dg-mask"/>
      <rect x="388" y="32" width="252" height="56" rx="6" class="dg-focal"/>
      <text x="514" y="56" text-anchor="middle" class="dg-name-focal">Fleet inventory &amp; metrics</text>
      <text x="514" y="74" text-anchor="middle" class="dg-sub-focal">version · HW rev · CPU/RAM · faults</text>
      <rect x="388" y="136" width="252" height="56" rx="6" class="dg-mask"/>
      <rect x="388" y="136" width="252" height="56" rx="6" class="dg-ghost"/>
      <text x="514" y="160" text-anchor="middle" class="dg-name">Targeted MCAP bag store</text>
      <text x="514" y="178" text-anchor="middle" class="dg-sub">fault window + retention policy</text>
      <line x1="20" y1="216" x2="640" y2="216" class="dg-rule"/>
      <line x1="20" y1="234" x2="44" y2="234" class="dg-line-accent" marker-end="url(#sf3-arrow-accent)"/>
      <text x="52" y="238" class="dg-legend">Focal: low-cost fleet visibility</text>
      <line x1="252" y1="234" x2="276" y2="234" class="dg-line-dashed" marker-end="url(#sf3-arrow)"/>
      <text x="284" y="238" class="dg-legend">Event-driven upload</text>
      <text x="640" y="238" text-anchor="end" class="dg-callout">Protects gross margin at scale.</text>
    </svg>
  </div>
  <figcaption><strong>Visibility without runaway cloud bills.</strong> Every robot stays queryable in seconds while multi-gigabyte camera and LiDAR captures move only when needed.</figcaption>
</figure>

---

## Habits that hold at every size

- **Version everything: code, configs, maps, environments, and hardware revisions.** Knowing what changed is what makes rollback calm.
- **Treat robots as replaceable machines, not pets.**
- **Get the right telemetry off the robot before you need it.**
- **Automate anything you have done by hand twice.** The third time is when someone forgets a step.
- **Don't build two stages ahead.** Kubernetes at robot one will slow you down just as badly as manual SSH at robot two hundred.

Scaling robots isn't a hardware problem with software bolted on, or a software problem with wheels attached. It's an operations system you build around the robot, one habit at a time.

Working through one of these transitions right now? Read [Deploying ROS in Production](/writing/ros-production-deployment/) for the release and rollback workflow, check out the [Robotics DevOps Engineer FAQ](/writing/robotics-devops-engineer/) if you're scoping a hire, or compare notes with me on [LinkedIn](https://www.linkedin.com/in/ragesh-ramachandran/).

---

### Further reading

- Earlier Medium edition: [Scaling Robots From Zero: What Breaks at 1, 10, 100 and 1,000](https://rragesh.medium.com/scaling-robots-from-zero-what-breaks-at-1-10-100-and-1-000-2139a13a9507)
- Joe Harris (Alloy): [How to deploy your first 1,000 robots](https://www.usealloy.ai/post/how-to-deploy-your-first-1000-robots)
- Companion stories on Medium: [A Robot Demo Day That Broke My Heart](https://rragesh.medium.com/a-robot-demo-day-that-broke-my-heart-and-how-it-changed-my-deployment-strategy-7318fa285160) · [Managing Multi-Robot Fleets](https://rragesh.medium.com/managing-multi-robot-fleets-6fa7fa3cd1d4) · [A Simple Way to Design Fault Detection for Robotics](https://rragesh.medium.com/a-simple-way-to-design-fault-detection-for-robotics-10590f3942b1)
