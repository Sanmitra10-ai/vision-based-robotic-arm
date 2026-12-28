# Vision-Based Robotic Arm for Color Sorting

A 6-servo robotic arm that uses a camera to find green and blue objects, picks the chosen one with taught poses, and places it in the drop zone for its color.

[Project post on LinkedIn](https://www.linkedin.com/posts/kundan-bodkhe-11478b289_robotics-computervision-automation-ugcPost-7416535251029676033-ozi1)

![Detection output on four generated test scenes](docs/detection_samples.png)

*Output of the project's detection function on computer-generated test scenes. The white line separates Target 1 (left) from Target 2 (right).*

## Features

- Green and blue detection with OpenCV (HSV thresholds)
- Locates the object at Target 1 or Target 2
- Teach-and-repeat: jog the arm, save poses, replay them
- Taught poses are saved to a JSON file
- Smooth servo motion on both the Python and Arduino sides
- Manual and automatic modes

## How it works

```
Camera -> Python (OpenCV) -> color + target -> taught pick poses -> USB serial -> Arduino -> 6 servos
```

1. Each frame is blurred, converted to HSV and masked for each color.
2. The largest contour is kept if its area is at least 1200 px.
3. Its horizontal center decides the target: left half = 1, right half = 2.
4. The arm replays the poses taught for that target, moves to the drop zone, opens the gripper and returns home.

The camera chooses *which* taught sequence to run. It does not calculate the object's exact position, so objects must sit where the poses were taught.

| Color | Hue | Saturation | Value | Drop base angle |
|---|---|---|---|---|
| Green | 35-85 | 80-255 | 80-255 | 100° |
| Blue | 100-130 | 120-255 | 80-255 | 90° |

Hue uses OpenCV's 0-179 scale.

### Detection

500 generated 640x480 scenes per color and condition. A scene counts as correct only if the target side is right and the other color is not reported.

| Condition | Green | Blue |
|---|---|---|
| Normal light | 100.0% | 99.8% |
| Bright (140%) | 100.0% | 99.4% |
| Heavy sensor noise | 100.0% | 100.0% |
| Warm color cast | 100.0% | 60.0% |
| Dim (45% brightness) | 45.6% | 44.8% |

| Other checks | Result |
|---|---|
| False detections with only red and yellow blocks | 0 / 500 |
| Green and blue in one scene, both located | 500 / 500 |
| Processing time per frame, both colors | about 4 ms on a 2-core cloud machine |

Detection is reliable in normal and bright light. Dim light is the main weakness, and warm light affects blue. Use even white lighting or retune the HSV limits.

Reproduce the results without any hardware:

```bash
pip install opencv-python numpy
python tests/evaluate_detection.py
```

### Cycle time

Calculated from the program's motion timing (30 steps x 0.03 s = 0.9 s per move). The arm itself can take longer on large moves.

| Color | Fixed drop and home moves | Each taught pose | Example: 4 poses |
|---|---|---|---|
| Green | 4.5 s | + 0.9 s | 8.1 s |
| Blue | 3.6 s | + 0.9 s | 7.2 s |

## Hardware

- Arduino board with a USB serial connection (9600 baud)
- 6 servo motors and a USB camera
- Servo power supply suited to your servos, with its ground connected to the Arduino ground

| Joint | Base | Shoulder | Elbow | Pitch | Roll | Gripper |
|---|---|---|---|---|---|---|
| Arduino pin | 3 | 5 | 6 | 9 | 10 | 11 |
| Start angle | 130° | 42° | 75° | 0° | 80° | 150° |

## Setup

1. Upload `arduino/robot_arm.ino` with the Arduino IDE. The servos move to their start angles on power-up, so keep clear of the arm.
2. Install the Python packages:
   ```bash
   pip install -r requirements.txt
   ```
3. Set your serial port in `python/main.py` (default `COM7`).
4. Run from the repository root:
   ```bash
   python python/main.py
   ```

## Usage

**Teach first.** The repository contains no taught poses. Press `1` or `2`, jog the arm through the pick (approach, lower, close gripper, lift) and press `P` at each pose. Repeat for the other target.

**Then pick.** Press `5`, then `G` for green or `B` for blue.

| Key | Action | Key | Action |
|---|---|---|---|
| `W` / `S` | Shoulder + / - | `1` / `2` | Select target to teach |
| `A` / `F` | Base + / - | `P` | Save current pose |
| `E` / `D` | Elbow + / - | `5` | Auto pick |
| `R` / `T` | Pitch + / - | `G` / `B` | Choose green / blue |
| `Q` / `Z` | Roll + / - | `H` | Home |
| `O` / `C` | Gripper + / - (open / close) | `X` | Exit |

Poses are saved to `targets01.json` in the folder you run the program from. `targets/targets01.json` is an empty template and is not loaded automatically.

## Known limitations

- If green and blue are both visible, only blue can be picked. A request for green reports "Color not visible".
- The last detection is never cleared, so the arm may try to pick an object that has been removed.
- Python sends commands faster than the Arduino can finish large moves. In a timing simulation the serial buffer overflowed and the Arduino then ignored later commands, including the return home. This still needs checking on the real arm.
- Joint angles are not limited in software. Stay within your servos' safe range when jogging.

## Project structure

```
arduino/robot_arm.ino         Servo control firmware
python/main.py                Vision, teaching and pick-and-place
targets/targets01.json        Empty pose template
tests/evaluate_detection.py   Offline detection test
docs/detection_samples.png    Sample test output
```

## Future improvements

- Fix the limitations above and record real pick-and-place trials
- YOLO-based object detection
- Depth estimation for better picking accuracy
- Full inverse kinematics
