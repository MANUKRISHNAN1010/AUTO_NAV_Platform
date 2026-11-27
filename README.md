# Autonomous Movement and Navigation of a Square Platform

A ROS 1 and Gazebo Classic project for simulating a square mobile platform that approaches a selected parking slot, turns into the slot, parks, reverses out, and returns to its starting area.

## Repository contents

```text
parking_platform_description/
├── CMakeLists.txt
├── package.xml
├── launch/
│   └── gazebo.launch
├── scripts/
│   └── targeted_park.py
├── urdf/
│   └── platform.urdf
├── worlds/
│   └── parking_lot.world
└── docs/
    ├── project reports
    └── presentation
```

## Requirements

This package is written for **ROS 1 with Gazebo Classic**. The commands below use ROS Noetic on Ubuntu 20.04 as an example. If you use another ROS 1 distribution, replace `noetic` with your installed distribution.

Install the required packages:

```bash
sudo apt update
sudo apt install ros-noetic-desktop-full ros-noetic-gazebo-ros   ros-noetic-gazebo-plugins ros-noetic-robot-state-publisher   ros-noetic-urdf ros-noetic-tf ros-noetic-geometry-msgs   ros-noetic-nav-msgs
```

Source ROS in each new terminal:

```bash
source /opt/ros/noetic/setup.bash
```

## Build the package

Create a catkin workspace if you do not already have one:

```bash
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws/src
```

Copy the `parking_platform_description` folder into `~/catkin_ws/src/`, then build:

```bash
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

## Run the simulation

Terminal 1 — start Gazebo and load the platform:

```bash
source /opt/ros/noetic/setup.bash
source ~/catkin_ws/devel/setup.bash
roslaunch parking_platform_description gazebo.launch
```

Terminal 2 — run the parking controller:

```bash
source /opt/ros/noetic/setup.bash
source ~/catkin_ws/devel/setup.bash
rosrun parking_platform_description targeted_park.py
```

When prompted, enter a parking slot number from **1 to 6**.

## Important notes

- The controller expects `/odom` from the Gazebo differential-drive plugin and publishes velocity commands to `/cmd_vel`.
- The launch file spawns the platform at approximately `x = -4 m`, matching the controller's assumed starting approach.
- The slot centre x-coordinates are configured as 2, 6, 10, 14, 18, and 22 metres. The parking depth is configured as `y = 6.8 m`.
- This repository has been reorganized and its package metadata, build file, launch-file location, and controller startup checks have been prepared. **The simulation has not been executed in a ROS/Gazebo environment here**, so test it in your installed ROS distribution and tune speeds/coordinates if needed.
- The URDF and world geometry have been retained from the supplied project files. Physical behaviour, wheel orientation, friction, and collision clearance should be validated in Gazebo.

## Documentation

Project reports and the presentation are stored in `docs/`.

## License

The package metadata currently declares MIT. Confirm that this license is appropriate for all project contributions before publishing.
