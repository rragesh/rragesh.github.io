### The deployment bottleneck in robotics

Good afternoon, everyone. Today I’m here to talk about DevOps for robotics. We don’t talk about it much in the ROS community, but it’s one of the keys to scaling robot deployments.

I’m Ragesh Ramachandran. I’m a research associate in the Software Engineering and System Integration team at Fraunhofer IPA in Germany. My research focuses on multi-robot systems and DevOps: how to manage software wherever more than one robot is involved.

Software deployment in robotics can be a nightmare. Developers typically push code to GitHub, GitLab, or a private server, where a build system runs unit and integration tests. At the deployment site, though, it can take a whole team to get that software running on physical hardware because there’s no streamlined process.

### Three ways to deploy ROS software

Before fixing the workflow, let’s look at three common ways to deploy ROS and ROS 2 applications:

- **Install from source.** Keep a `catkin` or `colcon` workspace directly on the robot. Pull the source code, then build and run the nodes locally.
- **Use a package manager.** Package the software for standard system tools such as `sudo apt install` or `snap install`.
- **Use containers.** Bundle an application, its dependencies, and configuration in a portable container image, such as a Docker image, for a more consistent environment.

### Why manual robot updates don’t scale

On Android or iOS, you tap Update and the app store handles the rest. Updating a robot from version 1.0 to 1.1 often looks like this:

1. Connect over SSH to the robot’s IP address.
2. Get the code or package using `git pull origin main` or `sudo apt install`.
3. Resolve dependencies manually. This gets painful if the `package.xml` files are incomplete.
4. If you’re building from source, compile on the robot with `colcon build` or `catkin_make`.
5. Launch and verify the nodes, for example with `ros2 launch` on ROS 2.

If each update takes five minutes, doing them one at a time takes 25 minutes for five robots and 500 minutes for 100. That’s a lot of repetitive manual work.

### What DevOps means for robotics

DevOps addresses this bottleneck. The web development industry has wrapped it in jargon, but the idea is straightforward: development and operations share responsibility for getting code from a developer’s laptop into production reliably.

Think of it as a continuous cycle:

- **Development:** Plan, write code, build, package, and test.
- **Operations:** Release, deploy, operate, and monitor in the field.

### Case study: 2D LiDAR at Better Factory

At Fraunhofer IPA, we needed to monitor how people moved across a large factory floor, including offices, inventory, R&D, and manufacturing areas, around the clock without disrupting daily work.

Rather than use one moving robot, we deployed a network of Raspberry Pi units paired with RPLIDAR A2 2D laser scanners. To set up each unit, we had to:

1. Flash the operating system onto an SD card and configure networking.
2. Install ROS and the system dependencies.
3. Configure the fixed position of each LiDAR scanner.
4. Launch and monitor the ROS nodes.

Repeating that process manually across ten or more edge devices was error-prone, especially as we added more devices.

### The open-source deployment pipeline

I built a pipeline to automate the path from commit to deployment:

1. **Provisioning with Raspberry Pi Imager.** Preconfigure the network settings and flash the base operating system onto each SD card.
2. **Testing and packaging with GitHub Actions and Docker.** Run unit and integration tests on commits or pull requests. When the tests pass, build the Docker image in the cloud and push it to Docker Hub.
3. **Fleet deployment with Ansible.** Use an inventory of device IP addresses and SSH authentication to run playbooks across the private network. The devices can pull updated container images in parallel.
4. **Monitoring with Portainer, Prometheus, and Grafana.** Use Portainer to inspect container health and resource usage. Prometheus collects system metrics such as CPU, memory, and network usage, and Grafana visualizes how they change over time.

### Introducing Robotair

This open-source stack works, but maintaining five or six separate tools takes time away from robotics engineering. Running GPU-based robotics simulation also takes extra setup in a general-purpose CI system such as GitHub Actions.

That led me to build [Robotair](https://robotair.io/), a DevOps platform for ROS-powered robots. In the talk, I introduced four parts of the workflow:

- Containerizing ROS applications.
- Testing code in cloud-based simulation.
- Deploying over-the-air (OTA) updates across a robot fleet.
- Monitoring robot health and telemetry from one dashboard.

### Three benefits of robotics DevOps

Whether you build your own pipeline or use a platform, adopting DevOps offers three benefits:

- **More reliable releases.** Automating builds and deployments reduces manual mistakes and configuration drift.
- **More confidence before shipping.** Automated tests and simulations catch problems before an update reaches the field.
- **Faster iteration.** A repeatable build and test workflow shortens the time it takes to get changes onto robots.

If you’re building a robotics company or scaling a fleet, start by setting up a deployment pipeline that connects version control to release.
