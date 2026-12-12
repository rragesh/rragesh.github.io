---
title: Why Your Robotics Startup Needs CI/CD From Day One
seoTitle: Why Your Robotics Startup Needs CI/CD From Day One
description: 'Why robotics startups need CI/CD from day one: what breaks with manual SSH updates, a practical five-day ROS 2 setup, and what not to overbuild early.'
summary: What breaks with manual SSH updates, a five-day ROS 2 setup, and what not to overbuild.
group: shipping-and-fleets
author: Ragesh Ramachandran
order: 5
mediumSources:
- https://medium.com/robotair/why-your-robotics-startup-needs-ci-cd-from-day-one-1db08d4ac689
- https://rragesh.medium.com/ci-cd-in-robotics-7761c7b4406b
---

You've probably lived through some version of this day.

After weeks of work, your team finishes a new version of the navigation or control stack. It ran great on the test bench. Confidence is high. Someone pushes the update to your three pilot robots before a customer visit. What could go wrong?

Minutes later, one robot won't respond to commands. Another misjudges turns. The third refuses to launch at all. Everyone scrambles onto laptops over Wi-Fi: was it a PID parameter tweak, an uncommitted Python package, a firmware mismatch, or a missing `apt` dependency? Usually it's two of those at once.

And the worst part isn't the bug. It's that going back to yesterday's working setup takes two hours of manual SSH work while everyone watches.

Early-stage robotics startups often treat CI/CD as a luxury they'll add "once we have twenty robots." Having built pipelines at Fraunhofer IPA, founded Robotair, and run delivery for more than 1,500 production robots, I believe the opposite: **day one is when CI/CD is cheapest to set up, and skipping it is one of the most expensive habits a small team can form.**

---

## Why "we'll do it by hand for now" gets expensive fast

When you only have two or three robots, logging in over SSH and running `git pull && colcon build` feels fast. What you don't see right away is the hidden tax:

- **No two robots stay identical.** One engineer installs a package on Robot 1 to fix a sensor test. Another tweaks a YAML file on Robot 2. A week later, the same Git branch behaves differently on both machines.
- **Debugging starts from guesswork.** When a robot stops moving, you lose half the afternoon figuring out *what code and config are actually on it* before you even look at the bug.
- **Only one person dares to deploy.** Releases turn into a stressful ritual owned by whoever built the workspace first.
- **Every manual fix disappears on the next reflash.** If it isn't in Git, your future self will hit the exact same bug again.

Without a repeatable build and release path, every update is a gamble.

---

## CI vs. Continuous Delivery vs. Continuous Deployment on real robots

Software teams lump "CI/CD" into one word, so let's split the three parts cleanly for robotics:

1. **Continuous Integration (CI):** every pull request builds the workspace from scratch in a clean environment and runs automated checks (linting, unit tests, launch tests). Bugs get caught in five minutes in the cloud instead of on the shop floor.
2. **Continuous Delivery:** every merged change produces a versioned, tested artifact (such as a Docker image or `.deb` package) that is ready to install on a robot whenever you choose.
3. **Continuous Deployment:** pushing every green build straight onto live robots automatically.

**For a robotics startup, automate Continuous Integration and Continuous Delivery on day one, and keep a human button press before updating a physical robot.** A robot has motors, batteries, and people standing near it. You want packaging to be automatic and activation to be deliberate.

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 01 · Delivery boundary</p>
    <p class="diagram-heading">Automate packaging end to end; gate activation on physical hardware</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 228" role="img" aria-labelledby="sc1-delivery-gate-title sc1-delivery-gate-desc">
      <title id="sc1-delivery-gate-title">Continuous Integration and Continuous Delivery with a human gate before live robots</title>
      <desc id="sc1-delivery-gate-desc">Every commit runs automated CI build and tests and Continuous Delivery image publishing, then pauses at a focal human approval gate before updating an idle physical robot.</desc>
      <defs>
        <pattern id="sc1-dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.85" class="dg-dot"/></pattern>
        <marker id="sc1-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" class="dg-arrow"/></marker>
        <marker id="sc1-arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" class="dg-arrow-accent"/></marker>
      </defs>
      <rect width="660" height="228" class="dg-bg"/>
      <rect width="660" height="228" fill="url(#sc1-dots)" opacity="0.55"/>
      <rect x="20" y="24" width="424" height="140" rx="8" class="dg-zone"/>
      <rect x="32" y="28" width="164" height="12" rx="2" class="dg-mask"/>
      <text x="114" y="37" text-anchor="middle" class="dg-tag">100% AUTOMATED ON MERGE</text>
      <line x1="140" y1="100" x2="176" y2="100" class="dg-line" marker-end="url(#sc1-arrow)"/>
      <line x1="308" y1="100" x2="340" y2="100" class="dg-line" marker-end="url(#sc1-arrow)"/>
      <line x1="428" y1="100" x2="492" y2="100" class="dg-line-accent" marker-end="url(#sc1-arrow-accent)"/>
      <rect x="444" y="78" width="40" height="14" rx="2" class="dg-mask"/>
      <text x="464" y="88" text-anchor="middle" class="dg-edge-focal">GATE</text>
      <rect x="32" y="68" width="108" height="64" rx="6" class="dg-mask"/>
      <rect x="32" y="68" width="108" height="64" rx="6" class="dg-node"/>
      <text x="86" y="96" text-anchor="middle" class="dg-name">CI Build</text>
      <text x="86" y="114" text-anchor="middle" class="dg-sub">colcon + tests</text>
      <rect x="176" y="68" width="132" height="64" rx="6" class="dg-mask"/>
      <rect x="176" y="68" width="132" height="64" rx="6" class="dg-node"/>
      <text x="242" y="96" text-anchor="middle" class="dg-name">Delivery</text>
      <text x="242" y="114" text-anchor="middle" class="dg-sub">image + GIT_SHA</text>
      <rect x="340" y="68" width="88" height="64" rx="6" class="dg-mask"/>
      <rect x="340" y="68" width="88" height="64" rx="6" class="dg-focal"/>
      <text x="384" y="96" text-anchor="middle" class="dg-name-focal">Approve</text>
      <text x="384" y="114" text-anchor="middle" class="dg-sub-focal">when idle</text>
      <rect x="492" y="68" width="148" height="64" rx="6" class="dg-mask"/>
      <rect x="492" y="68" width="148" height="64" rx="6" class="dg-node"/>
      <text x="566" y="96" text-anchor="middle" class="dg-name">Physical robot</text>
      <text x="566" y="114" text-anchor="middle" class="dg-sub">motors &amp; sensors</text>
      <line x1="20" y1="184" x2="640" y2="184" class="dg-rule"/>
      <rect x="20" y="196" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="40" y="205" class="dg-legend">Focal: deliberate release trigger while docked</text>
      <text x="640" y="205" text-anchor="end" class="dg-callout">Never update mid-mission.</text>
    </svg>
  </div>
  <figcaption><strong>Continuous Delivery, deliberate deployment.</strong> Every green merge produces a ready-to-run image immediately without risking a moving robot.</figcaption>
</figure>

---

## A practical five-day CI/CD setup for a small ROS 2 team

You don't need a dedicated platform team or a month off product work. If you have a ROS 2 repository in GitHub or GitLab and one test robot, you can put the core loop in place in a single week:

| Day | What to put in place | How you know it works |
| --- | --- | --- |
| **Day 1: Lock the environment in Git** | Commit your `Dockerfile` (or `pixi.toml` + `pixi.lock`), `package.xml` dependencies, launch files, and default YAML configs. Keep secrets and per-robot calibration outside the image. | A teammate clones the repo on a clean machine and builds the workspace without asking you a single setup question. |
| **Day 2: Automate PR build and tests** | Add a GitHub Actions or GitLab CI workflow that runs `rosdep`, `colcon build`, and `colcon test` on every pull request, and blocks broken merges. | Opening a PR with a broken import or failing unit test turns red within minutes and saves the test report. |
| **Day 3: Publish versioned images** | On merge to `main`, build a slim runtime container stamped with the semantic version and Git commit SHA, and push it to your registry. Never tag production robots with `:latest`. | Your bench robot pulls and runs the exact versioned image without running `colcon build` locally. |
| **Day 4: Add one real smoke check** | Add one automated check around the failure you hit most often: a launch test, a short `rosbag2` replay, or a `HEALTHCHECK` verifying a key topic publishes data. | A bad parameter change fails the check automatically instead of silently starting dead nodes. |
| **Day 5: Practice a rollback** | Keep the previous release file next to the current one on the bench robot. Deploy a broken config on purpose, then switch back to the last working version. | Someone who didn't write the pipeline can check what version is running, roll back in under a minute, and verify the robot works. |

If you want copy-pasteable code for Days 2 through 5 (including a multi-stage ROS 2 Jazzy `Dockerfile`, topic health check, and Docker Compose rollback drill), I wrote the full walkthrough in [Deploying ROS in Production: From CI to Rollback](/writing/ros-production-deployment/).

> **Tip for fast local dev:** if rebuilding heavy Docker dev containers on laptops is slowing your engineers down, look at [Pixi with RoboStack](https://rragesh.medium.com/faster-ros2-development-with-pixi-8b59ba98f32b) for fast, lockfile-pinned local builds and CI tests, then wrap that same lockfile in a thin Docker image for robot deployment.

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 02 · Five-day rollout</p>
    <p class="diagram-heading">One week from manual SSH edits to verified one-minute rollbacks</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 248" role="img" aria-labelledby="sc2-five-day-steps-title sc2-five-day-steps-desc">
      <title id="sc2-five-day-steps-title">Five-day ROS 2 startup CI/CD implementation steps</title>
      <desc id="sc2-five-day-steps-desc">Day 1 locks environment in Git, Day 2 automates PR builds, focal Day 3 publishes versioned container images, Day 4 adds a ROS smoke check, and Day 5 rehearses rollback.</desc>
      <defs>
        <pattern id="sc2-dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.85" class="dg-dot"/></pattern>
      </defs>
      <rect width="660" height="248" class="dg-bg"/>
      <rect width="660" height="248" fill="url(#sc2-dots)" opacity="0.55"/>
      <rect x="30" y="72" width="120" height="32" class="dg-zone"/>
      <rect x="150" y="72" width="120" height="32" class="dg-zone"/>
      <rect x="270" y="72" width="120" height="32" class="dg-focal"/>
      <rect x="390" y="72" width="120" height="32" class="dg-zone"/>
      <rect x="510" y="72" width="120" height="32" class="dg-zone"/>
      <g text-anchor="middle">
        <text x="90" y="36" class="dg-tag">D1</text><line x1="90" y1="44" x2="90" y2="64" class="dg-line"/>
        <text x="210" y="36" class="dg-tag">D2</text><line x1="210" y1="44" x2="210" y2="64" class="dg-line"/>
        <text x="330" y="36" class="dg-tag-focal">D3</text><line x1="330" y1="44" x2="330" y2="64" class="dg-line-accent"/>
        <text x="450" y="36" class="dg-tag">D4</text><line x1="450" y1="44" x2="450" y2="64" class="dg-line"/>
        <text x="570" y="36" class="dg-tag">D5</text><line x1="570" y1="44" x2="570" y2="64" class="dg-line"/>
      </g>
      <circle cx="90" cy="88" r="20" class="dg-mask"/><circle cx="90" cy="88" r="20" class="dg-node"/>
      <circle cx="210" cy="88" r="20" class="dg-mask"/><circle cx="210" cy="88" r="20" class="dg-node"/>
      <circle cx="330" cy="88" r="20" class="dg-mask"/><circle cx="330" cy="88" r="20" class="dg-focal"/>
      <circle cx="450" cy="88" r="20" class="dg-mask"/><circle cx="450" cy="88" r="20" class="dg-node"/>
      <circle cx="570" cy="88" r="20" class="dg-mask"/><circle cx="570" cy="88" r="20" class="dg-node"/>
      <g text-anchor="middle">
        <text x="90" y="92" class="dg-tag">GIT</text>
        <text x="210" y="92" class="dg-tag">CI</text>
        <text x="330" y="92" class="dg-tag-focal">IMG</text>
        <text x="450" y="92" class="dg-tag">CHK</text>
        <text x="570" y="92" class="dg-tag">REV</text>
        <text x="90" y="136" class="dg-name">Lock env</text>
        <text x="90" y="154" class="dg-sub">Dockerfile /</text>
        <text x="90" y="170" class="dg-sub">pixi.lock</text>
        <text x="210" y="136" class="dg-name">PR checks</text>
        <text x="210" y="154" class="dg-sub">rosdep + build</text>
        <text x="210" y="170" class="dg-sub">+ colcon test</text>
        <text x="330" y="136" class="dg-name-focal">Ship image</text>
        <text x="330" y="154" class="dg-sub-focal">version + SHA</text>
        <text x="330" y="170" class="dg-sub-focal">no :latest</text>
        <text x="450" y="136" class="dg-name">Smoke gate</text>
        <text x="450" y="154" class="dg-sub">topic health /</text>
        <text x="450" y="170" class="dg-sub">bag replay</text>
        <text x="570" y="136" class="dg-name">Rollback drill</text>
        <text x="570" y="154" class="dg-sub">break config,</text>
        <text x="570" y="170" class="dg-sub">revert &lt;1 min</text>
      </g>
      <line x1="20" y1="206" x2="640" y2="206" class="dg-rule"/>
      <circle cx="28" cy="224" r="6" class="dg-focal"/>
      <text x="42" y="228" class="dg-legend">Focal: stops compiling on the robot forever</text>
      <text x="640" y="228" text-anchor="end" class="dg-callout">No dedicated platform team needed.</text>
    </svg>
  </div>
  <figcaption><strong>Small habits compound immediately.</strong> By Friday, any teammate can deploy a versioned artifact and recover from a bad config without tribal knowledge.</figcaption>
</figure>

---

## Layer your tests where they pay off

Don't try to simulate an entire warehouse in week one. Add tests in order of speed and cost:

- **Every pull request (seconds to a few minutes):** compiler warnings, `ament_flake8` / linter checks, and fast C++ or Python unit tests for pure logic.
- **Every merge or nightly build (minutes):** ROS 2 launch integration tests and replaying a short recorded MCAP / rosbag against perception or localization.
- **Before field rollout:** a cold boot and functional check on a real bench or lab robot using the exact container digest you plan to ship. Simulation catches math and logic regressions; only real hardware catches serial permissions, USB bus resets, and camera driver mismatches.

One security habit worth adding early: keep robot SSH keys and production registry credentials **out** of pull-request CI jobs, and if you hook a self-hosted runner up to test hardware, isolate it from customer networks.

<figure class="concept-diagram">
  <div class="diagram-header">
    <p class="diagram-eyebrow">Figure 03 · Layered verification</p>
    <p class="diagram-heading">Match each test tier to the bugs only that layer can catch</p>
  </div>
  <div class="diagram-canvas">
    <svg viewBox="0 0 660 256" role="img" aria-labelledby="sc3-test-layers-title sc3-test-layers-desc">
      <title id="sc3-test-layers-title">Three layered robotics test tiers from PR checks to bench hardware</title>
      <desc id="sc3-test-layers-desc">Three stacked test layers: top L3 bench hardware catches serial, USB, and camera driver issues before rollout; middle L2 merge/nightly runs launch tests and MCAP replays; focal bottom L1 runs lint and fast unit tests on every PR.</desc>
      <defs>
        <pattern id="sc3-dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.85" class="dg-dot"/></pattern>
      </defs>
      <rect width="660" height="256" class="dg-bg"/>
      <rect width="660" height="256" fill="url(#sc3-dots)" opacity="0.55"/>
      <text x="48" y="34" text-anchor="middle" class="dg-tag">REALISM</text>
      <line x1="48" y1="46" x2="48" y2="192" class="dg-line"/>
      <polygon points="44,50 52,50 48,42" class="dg-arrow"/>
      <text x="48" y="210" text-anchor="middle" class="dg-tag">SPEED</text>
      <rect x="96" y="36" width="544" height="52" rx="4" class="dg-mask"/>
      <rect x="96" y="36" width="544" height="52" rx="4" class="dg-node"/>
      <text x="112" y="66" class="dg-tag">L3 · BENCH ROBOT</text>
      <text x="248" y="66" class="dg-name">Real hardware cold-boot</text>
      <text x="624" y="66" text-anchor="end" class="dg-sub">USB, serial &amp; camera drivers</text>
      <rect x="96" y="92" width="544" height="52" rx="4" class="dg-mask"/>
      <rect x="96" y="92" width="544" height="52" rx="4" class="dg-node"/>
      <text x="112" y="122" class="dg-tag">L2 · MERGE / NIGHT</text>
      <text x="248" y="122" class="dg-name">Launch tests &amp; MCAP replay</text>
      <text x="624" y="122" text-anchor="end" class="dg-sub">topics, TF &amp; perception</text>
      <rect x="96" y="148" width="544" height="52" rx="4" class="dg-mask"/>
      <rect x="96" y="148" width="544" height="52" rx="4" class="dg-focal"/>
      <text x="112" y="178" class="dg-tag-focal">L1 · EVERY PR</text>
      <text x="248" y="178" class="dg-name-focal">Compiler, lint &amp; unit tests</text>
      <text x="624" y="178" text-anchor="end" class="dg-sub-focal">seconds in cloud CI</text>
      <line x1="20" y1="220" x2="640" y2="220" class="dg-rule"/>
      <rect x="20" y="232" width="14" height="10" rx="2" class="dg-focal"/>
      <text x="40" y="241" class="dg-legend">Focal: fast feedback gate on every pull request</text>
      <text x="640" y="241" text-anchor="end" class="dg-callout">Simulation catches math; hardware catches drivers.</text>
    </svg>
  </div>
  <figcaption><strong>Speed at the bottom, physical truth at the top.</strong> Start with one fast PR check and one recorded bag from a real bug—don't spend months building a giant simulator first.</figcaption>
</figure>

---

## Four things NOT to build at a seed-stage startup

Moving fast still matters. Save your engineering hours by skipping these until the fleet actually forces your hand:

1. **Kubernetes on the robot.** For single-computer robots, Docker Compose (or Podman with systemd) plus Ansible does the job with a fraction of the complexity.
2. **A homegrown fleet management cloud.** For your first two to five robots, a clean inventory file, outbound WireGuard/Tailscale VPN, and an Ansible playbook beat spending three months building an internal web portal.
3. **A giant simulation test suite nobody maintains.** Start with one recorded failure that hurt you in real life. Add scenarios when real bugs earn them.
4. **Dashboards nobody reads.** Start with four signals: is the robot online, what exact version is it running, is disk/CPU healthy, and did the last update pass its health check?

---

## How to tell your setup is working

Watch three simple numbers across your next few releases:

- how long it takes to go from a merged PR to a tested release running on the bench;
- how often an update needs a hotfix right after deployment;
- how many minutes it takes a teammate to roll back a bad update to a working robot.

When any engineer on the team (not just the person who set up Docker) can ship a small change, verify the running commit SHA in the robot's logs, and roll back calmly if something looks off, you have a real foundation.

From there:

- Ready to wire up digest-pinned releases, ROS topic health checks, and rollback? Go to [Deploying ROS in Production: From CI to Rollback](/writing/ros-production-deployment/).
- Curious what breaks next as you grow from 1 robot to 10, 100, and 1,000? Read [Scaling Robot Fleets](/writing/scaling-robot-fleets/).
- Wondering when to turn these responsibilities into a dedicated hire? Check the [Robotics DevOps Engineer FAQ](/writing/robotics-devops-engineer/).

---

### Earlier writing

- [Why Your Robotics Startup Needs CI/CD From Day One](https://medium.com/robotair/why-your-robotics-startup-needs-ci-cd-from-day-one-1db08d4ac689) (originally published in Robotair)
- [A Robot Demo Day That Broke My Heart (And How It Changed My Deployment Strategy)](https://rragesh.medium.com/a-robot-demo-day-that-broke-my-heart-and-how-it-changed-my-deployment-strategy-7318fa285160)
- [CI/CD in Robotics](https://rragesh.medium.com/ci-cd-in-robotics-7761c7b4406b)
