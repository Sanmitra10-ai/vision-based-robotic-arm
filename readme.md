# vision-based-robotic-arm
Vision-guided robotic arm for color-based pick-and-place sorting
# Vision-Based Robotic Arm for Color Sorting

This project demonstrates a vision-guided robotic arm capable of detecting colored objects and performing automated pick-and-place operations.

## Overview

The system integrates computer vision with robotic control to:
- Detect object color (Green / Blue)
- Identify object position (Target 1 / Target 2)
- Execute smooth pick-and-place motion
- Sort objects into predefined locations

## Features

- Real-time color detection using OpenCV
- Smooth servo motion control via Arduino
- Teach-and-repeat functionality (pose memory)
- Persistent storage of target positions (JSON)
- Manual + automatic operation modes

## Workflow

1. Teach pick positions for Target 1 and Target 2  
2. Camera detects object color and location  
3. User selects desired color  
4. Robot picks object from detected target  
5. Robot places object in correct bin  

## Tech Stack

- Python
- OpenCV
- Arduino
- Servo Motors
- Serial Communication

## Installation

```bash
pip install -r requirements.txt
Run
python python/main.py
Controls
W/S → Shoulder
A/F → Base
E/D → Elbow
O/C → Gripper
1 / 2 → Select target
P → Save pose
5 → Auto pick
H → Home
X → Exit
Future Improvements
YOLO-based object detection
Depth estimation for better picking accuracy
Full inverse kinematics implementation
