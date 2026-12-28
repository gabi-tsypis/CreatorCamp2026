# Creator Camp 2026 – Robotics

A MicroPython-based robot control system developed for **Creator Camp 2026**.

This project was created to control a four-wheel-drive robot with a five-axis robotic arm and servo-powered claw using a Raspberry Pi Pico W/2 W.

The software provides a hardware abstraction library, a configurable robot control program, and a browser-based gamepad interface. It was designed to let middle school students program their robot's behavior in Python without needing to manage the underlying motor control and wireless communication.

## Project Overview

The original robot featured:

- Four TT DC drive motors
- Five servo-controlled arm axes
- One servo-controlled claw
- Raspberry Pi Pico W/2 W
- Wireless control over Wi-Fi
- Browser-based virtual gamepad
- Support for compatible physical gamepads through a computer browser

The project separates hardware control, student-programmable behavior, and wireless communication into separate Python files.

## Repository Structure

```text
CreatorCamp-2026/
│
├── tonkalib.py       # Hardware control and controller library
├── robot.py          # Robot behavior and control mappings
├── wifi_config.py    # Wi-Fi credentials
├── main.py           # Web server and controller communication
│
└── README.md
```

## Software

### tonkalib.py

The main hardware abstraction library.

Provides classes for:
- DC motor control using PWM
- Servo positioning and movement
- Four-motor drivetrain control
- Five-axis robotic arm control
- Gamepad button and joystick state management

The library exposes two shared objects:

```python
robot
controller
```

These are used by `robot.py` to interact with the robot and read controller inputs.

### robot.py

Contains the robot's behavior and controller mappings.

This is the primary file intended to be modified when changing how the robot responds to controller inputs.

The `loop()` function is repeatedly called while the controller connection is active.

### wifi_config.py

Contains the Wi-Fi network configuration used by the Raspberry Pi Pico.

```python
SSID = "YOUR_WIFI_NAME"
PASSWORD = "YOUR_WIFI_PASSWORD"
```

Update these to match your actual wifi credentials. 
### main.py

Handles:
- Connecting the Pico to Wi-Fi
- Hosting the browser-based controller
- Receiving controller input over WebSockets
- Updating the shared controller state
- Running the robot control loop
- Monitoring controller communication timeouts

## Browser Controller

The robot can be controlled through a web browser on a device connected to the same Wi-Fi network.

When the Pico successfully connects, its IP address is printed to the serial console.

Open that IP address in a browser to access the virtual controller.

The interface includes two virtual joysticks, directional buttons, face buttons, shoulder buttons, and triggers.

Compatible physical gamepads can also be used through the browser's Gamepad API.

## Hardware Configuration

The original software was written for a specific robot build.

The motor and servo GPIO assignments are defined in `tonkalib.py`. Different robot builds may require changes to these assignments, servo ranges, movement steps, and motor direction mappings.

The original robot's 3D-printed mechanical components are not included in this repository.

## Reusing the Project

Although developed for Creator Camp, parts of this project may be useful for other Raspberry Pi Pico-based robotics projects.

Potential uses include:

- Four-TT-motor robot platforms
- Differential-drive robots
- Servo-controlled robotic arms
- Small robotics projects using a browser-based gamepad

Adapting the software to a different robot may require hardware changes, GPIO remapping, mechanical adjustments, and modifications to `robot.py`.

The project is provided as an example and starting point rather than a universal plug-and-play robotics platform.

## Dependencies

The original project uses:

- MicroPython
- Microdot
- Microdot WebSocket support
- A Raspberry Pi Pico W/2 W
- A compatible web browser

## Project History

This project was developed for the **2026 Creator Camp**, a middle school robotics camp.

Students worked with a four-wheel-drive robot featuring a five-axis robotic arm and claw. The software allowed students to focus on writing Python code to control their robots while the underlying hardware and networking systems were handled by the supporting library.

The camp has concluded, and this repository preserves the software from that project.

**Status:** Archived project. No further development is currently planned.
