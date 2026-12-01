# AETHER — Gesture-Controlled Particle System

A real-time interactive particle visualization that transforms hand gestures into dynamic digital shapes.

AETHER is a Python-based project that combines computer vision, hand tracking, and 3D particle rendering to create an experience that can be controlled without touching a keyboard or mouse. Using a webcam, the system recognizes different hand gestures and translates them into visual transformations in a virtual space.

From a floating cosmic particle field to a rotating Saturn, the visuals respond directly to the user's movements.

---

## Overview

The idea behind AETHER is to explore a more natural way of interacting with digital visuals.

Instead of relying on traditional input devices, the project uses hand tracking to control particle-based objects in real time. Each gesture triggers a different visual state, while hand movement can influence the position of the rendered objects.

The result is a small interactive environment where computer vision and generative graphics work together.

## Features

- **Real-Time Hand Tracking** — Detects hand landmarks through a webcam using MediaPipe.
- **Gesture Recognition** — Recognizes predefined hand gestures and maps them to visual modes.
- **Particle Morphing** — Transforms thousands of particles between different shapes using smooth interpolation.
- **Interactive 3D Visualization** — Renders particle objects in a 3D environment using OpenGL.
- **Hand-Controlled Movement** — Uses hand position to control the movement of selected visual objects.
- **Dynamic Particle Effects** — Includes particle rotation, movement, color variations, glow effects, and pulsing animations.
- **Multiple Visual Modes** — Switches between different particle formations based on detected gestures.

## Gesture Controls

| Hand Gesture | Visual Mode | Description                                  |
| ------------ | ----------- | -------------------------------------------- |
| Open Hand    | Cosmos      | Creates a floating cosmic particle field.    |
| Index Finger | Saturn      | Forms a planet surrounded by particle rings. |
| Peace Sign   | I LOVE YOU  | Transforms particles into a text formation.  |
| Closed Fist  | Heart       | Creates a particle-based heart shape.        |

The system continuously tracks the hand and updates the visual state according to the detected gesture.

## Preview

\<!-- Add project screenshots or GIFs here -->

\<p align="center">   \<img src="doc/ss1.png" width="80%" alt="AETHER particle visualization"/> \</p>

\<p align="center">   \<i>Interactive particle visualization controlled through hand gestures.\</i> \</p>

## Tech Stack

| Technology  | Purpose                                             |
| ----------- | --------------------------------------------------- |
| Python 3.11 | Core application and logic                          |
| OpenCV      | Webcam capture and image processing                 |
| MediaPipe   | Hand landmark detection                             |
| NumPy       | Particle generation and numerical operations        |
| Pygame      | Window management and event handling                |
| PyOpenGL    | 3D rendering and particle visualization             |
| Threading   | Separates camera processing from the rendering loop |

## How It Works

AETHER uses a combination of computer vision and real-time graphics.

1. **Camera Input** — The webcam captures frames of the user's hand.
2. **Hand Detection** — MediaPipe identifies hand landmarks and tracks their positions.
3. **Gesture Classification** — The detected landmarks are analyzed to determine the current hand gesture.
4. **Shape Selection** — Each gesture is mapped to a predefined particle formation.
5. **Particle Transformation** — The particle system gradually interpolates toward the target shape.
6. **Rendering** — OpenGL renders the particles and visual effects inside the interactive environment.

Camera processing runs on a separate thread to help keep the rendering loop responsive.

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/aether-gesture-particle-system.git
cd aether-gesture-particle-system
```

### 2. Create a Virtual Environment

Python 3.11 is recommended.

```bash
python3.11 -m venv .venv
```

Activate the environment:

**macOS / Linux**

```bash
source .venv/bin/activate
```

**Windows**

```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install numpy pygame opencv-python mediapipe PyOpenGL PyOpenGL_accelerate
```

## Usage

Run the application:

```bash
python index2.py
```

Make sure your webcam is available and camera access has been granted to your terminal or Python application.

Move your hand in front of the camera and try the supported gestures to switch between particle visualizations.

### Keyboard Controls

| Key   | Action                      |
| ----- | --------------------------- |
| `Q`   | Close the camera preview    |
| `ESC` | Exit the main visualization |

## Project Structure

```text
aether-gesture-particle-system/
│
├── index2.py
├── README.md
├── requirements.txt
│
└── doc/
    └── ss1.png
```

## Requirements

- Python 3.11
- Webcam
- OpenGL-compatible graphics environment
- macOS, Windows, or Linux environment with compatible dependencies

## Project Goals

This project was built as an exploration of the relationship between computer vision and interactive visual experiences.

It also serves as a practical learning project for:

- Real-time computer vision
- Hand landmark detection
- Gesture-based interaction
- 3D graphics programming
- Particle systems
- Animation and interpolation
- Python multithreading

## Future Improvements

AETHER is an ongoing experiment, and there are several ideas I would like to explore further:

- More gestures and particle formations
- Improved gesture recognition stability
- More advanced particle physics
- Shader-based glow and bloom effects
- Better depth estimation and spatial interaction
- A more polished user interface
- Customizable colors and particle behavior

## Author

**Revaldi Ermansyah**

Exploring software development, computer vision, interactive systems, and creative programming.

---

\<p align="center">
&#x20; Built with Python, curiosity, and a little bit of cosmic energy.
\</p>
