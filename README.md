# ros2-mobile-robot-simulation
Project Overview
This project demonstrates a modular robot control system built on ROS 2 Kilted and simulated in Gazebo Sim (Harmonic). It features a differential drive robot equipped with LIDAR for perception and navigation.
Key Features
Node Architecture: Specialized nodes including sensor_publisher for telemetry and robot_base_server for logic.
Custom Interfaces:
Messages: Custom .msg files for battery and system health.
Services: A CheckStatus Request/Response service for LIDAR calibration.
Actions: A Maps.action interface providing goal-based navigation with real-time feedback.
Gazebo Integration: A 2-wheeled robot model with realistic inertial properties and a GPU-based LIDAR sensor.
The Bridge: Uses ros_gz_bridge to map simulation physics to ROS 2 topics like /scan and /cmd_vel.
Prerequisites
Ubuntu 24.04 
ROS 2 Kilted 
Gazebo Harmonic 
Installation & Usage
Source the Environment:
Bash
source /opt/ros/kilted/setup.bash
Build the Project:
Bash
colcon build --packages-select full_system_pkg full_interfaces
source install/setup.bash
Launch Simulation:
Bash
ros2 launch full_system_pkg full_system.launch.py
Demonstration
The system successfully validates:
Perception: Detecting obstacles via LIDAR.
Actuation: Sending velocity commands to the /cmd_vel topic.
Dynamics: Changing parameters like max_speed during runtime.
