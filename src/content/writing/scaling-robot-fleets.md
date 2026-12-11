---
title: 'Scaling Robot Fleets: What Breaks at 1, 10, 100, and 1,000'
seoTitle: 'Scaling Robot Fleets: What Breaks at 1, 10, 100, and 1,000'
description: 'What breaks as a robot fleet grows through 1, 10, 100, and 1,000 units: failure modes, readiness signals, and what to invest in next at every stage.'
summary: Failure modes, readiness signals, and what to invest in next at each fleet stage.
group: shipping-and-fleets
author: Ragesh Ramachandran
order: 2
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
