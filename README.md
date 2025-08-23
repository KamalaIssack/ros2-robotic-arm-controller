# ros2-robotic-arm-controller
ROS 2 vision-driven action control of a DOFBOT arm (OpenCV + Actions)

> Isaac:
# ros2-robotic-arm-controller

Vision-driven ROS 2 action control for a 6-DoF DOFBOT arm (Raspberry Pi 4 + OpenCV + Actions).

![ROS 2](https://img.shields.io/badge/ROS%202-Humble-blue)
![Python](https://img.shields.io/badge/Python-3.10+-blue)
![License: MIT](https://img.shields.io/badge/License-MIT-green)

---

## Overview

ros2-robotic-arm-controller couples computer vision with robot motion using ROS 2. A camera on the end-effector detects a target color (e.g., red) and publishes that color on a topic. An action client subscribes to the topic and sends a goal to an action server, which moves the arm to a predefined position and streams feedback until completion.
Design choices: topics for continuous sensing, actions for long-running motion with feedback and a final result.

---

## What you’ll learn / demo

* Clean separation of perception (OpenCV) and actuation (action server).
* How to define and use a custom action interface.
* How to wire topic → action client → action server in ROS 2.

---

## System architecture


camera (USB/CSI)
      │
      ▼
Vision Node (vision_node.py) ── publishes ──▶ /detected_color : std_msgs/String
                                               ("red" | "none" | ...)
                                                 │
                                                 ▼
Action Client (action_client_node.py) ── sends goal ──▶ MoveArm action
                                                        (position="red")
                                                        │
                                                        ▼
Action Server (action_server_node.py) ── moves arm via Arm_Lib
   └─ publishes feedback (status_message)
   └─ returns result (success, message)


Packages in this repo

* camera_interfaces/ — action definition

  * action/MoveArm.action
* camera_status_node/ — executable nodes

  * scripts/vision_node.py
  * scripts/action_client_node.py
  * scripts/action_server_node.py
  * (optional) launch/bringup.launch.py

---

## Action interface

camera_interfaces/action/MoveArm.action


# Goal
string position
---
# Result
bool success
string message
---
# Feedback
string status_message


---

## Node roles

### vision_node.py

* Opens camera, converts BGR→HSV, thresholds for target color inside a calibrated ROI.
* When the % of target pixels exceeds a threshold, publishes "red" on /detected_color; otherwise "none" (or no publish).
* Shows a preview window with ROI rectangle (optional).

### action_client_node.py

* Subscribes to /detected_color.
* On "red" | "green" | "blue", sends MoveArm goal (`position=<color>`).
* Logs feedback (`status_message`) and final result.

### action_server_node.py

* Accepts MoveArm goals, selects target joint angles based on position.
* Drives the arm via Arm_Lib (DOFBOT) and periodically publishes feedback.
* Sets Result {success, message} on completion.

> This README explains architecture and usage. See source files in the paths above for full code.

---

## Prerequisites

* ROS 2 Humble (Ubuntu 22.04). Foxy can work with minor changes.
* Python 3.10+
* OpenCV for Python: pip install opencv-python (or system packages)
* DOFBOT Arm\_Lib installed and working with your hardware
* Raspberry Pi 4 (or x86\_64) with a supported camera

> Safety: clear the arm’s workspace; secure the base; keep hands away during motion.

---

## Repository layout (expected)


ros2-robotic-arm-controller/
├── camera_interfaces/
│   ├── action/
│   │   └── MoveArm.action
│   ├── CMakeLists.txt
│   └── package.xml
├── camera_status_node/
│   ├── scripts/
│   │   ├── vision_node.py
│   │   ├── action_client_node.py
│   │   └── action_server_node.py
│   ├── CMakeLists.txt
│   └── package.xml
├── assets/                # screenshots, diagrams (optional)
├── README.md
├── LICENSE
└── .gitignore


---

## Install & build

Clone this repo into your ROS 2 workspace src/ and build:

> Isaac:
# 1) In your ROS 2 workspace
cd ~/ros2_ws/src
git clone https://github.com/<your-user>/ros2-robotic-arm-controller.git

# 2) Build
cd ~/ros2_ws
colcon build --symlink-install

# 3) Source (every new terminal)
source ~/ros2_ws/install/setup.bash


Sanity check:


ros2 interface show camera_interfaces/action/MoveArm
# Should print Goal/Result/Feedback as above


---

## Quick start (3 terminals)


# Terminal 1 — Vision
source ~/ros2_ws/install/setup.bash
ros2 run camera_status_node vision_node.py

# Terminal 2 — Action Server
source ~/ros2_ws/install/setup.bash
ros2 run camera_status_node action_server_node.py

# Terminal 3 — Action Client
source ~/ros2_ws/install/setup.bash
ros2 run camera_status_node action_client_node.py


Demo: place a red object in view.
You should see:

* Vision: publishes "red" on /detected_color.
* Client: sends goal, logs feedback lines like “Moving… 20%…”.
* Server: executes motion, returns success=true, message="Arm moved to red".

---

## Optional: single-command launch

Add camera_status_node/launch/bringup.launch.py:


from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(package='camera_status_node', executable='vision_node.py', output='screen'),
        Node(package='camera_status_node', executable='action_server_node.py', output='screen'),
        Node(package='camera_status_node', executable='action_client_node.py', output='screen'),
    ])


Run:


ros2 launch camera_status_node bringup.launch.py


---

## Configuration tips

* Camera index: adjust in vision_node.py if not /dev/video0.
* Color thresholds: tune HSV lower/upper bounds for your lighting.
* ROI sizing: set pixels-per-cm and ROI width/height based on your camera and scene.
* Joint targets: in action_server_node.py, define safe angles for each color.

---

## Troubleshooting

* “Unknown package ‘camera\_interfaces’”
  You forgot to source install/setup.bash in this terminal.
* Wrong action fields at runtime
  Edit MoveArm.action (Goal/Result/Feedback order as above), then clean rebuild:

  
  cd ~/ros2_ws
  rm -rf build/ install/ log/
  colcon build --symlink-install
  source install/setup.bash
  
* No camera found
  Try indices 0..3; check v4l2-ctl --list-devices; confirm user is in video group.
* Arm not moving
  Verify Arm_Lib connectivity; test a simple write command outside ROS; confirm torque enabled and power supply stable.

---

## Add screenshots (optional)

Place images into assets/ and reference them:


![Vision output](assets/vision.png)
![Action server logs](assets/server.png)
![Action client logs](assets/client.png)


---

## .gitignore (important)

Ensure your repo ignores build artifacts and caches:


# ROS 2
build/
install/
log/

# Python
__pycache__/
*.py[cod]

# Virtual envs
.venv/
venv/
.env

# Editors / OS
.vscode/
.idea/
.DS_Store


---

## Roadmap / extensions

* Multi-color policies (priority, round-robin).
* Pick-and-place (add gripper control and waypoints).
* Parameterize thresholds and joint targets via ROS 2 parameters.
* Robust error handling, preemption, and goal cancel.
* Launch files per platform (RPi/x86), RViz visualization.

---

## License

MIT — see LICENSE.

---

## Contributing

Issues and pull requests are welcome. For substantial changes, open an issue first to discuss scope and design.

---

## Acknowledgments

Built for educational demonstration of ROS 2 topics and actions with OpenCV-based perception and a DOFBOT 6-DoF arm.
