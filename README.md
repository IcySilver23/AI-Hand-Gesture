# AI Hand Gesture — Creative Air Drawing

A simple interactive air-drawing demo that uses MediaPipe hands and OpenCV to let you draw on a virtual canvas with hand gestures. The project is implemented in `main.py` and uses your webcam to track both hands. It supports drawing, shape recognition (line/circle), color picking, saving the canvas, and clearing the canvas — all via intuitive dual-hand gestures.

## Features
- Real-time hand tracking (MediaPipe)
- Draw by pinching with the left hand
- Automatic detection and rendering of straight lines and circles when finishing a stroke
- Right-hand color picking (tap the color bar at the top) and gesture-based color change
- Save the drawing with a right-hand OK gesture
- Clear the canvas with a left-hand OK gesture

## Gesture mappings (as implemented in `main.py`)
- Left hand
  - Pinch: draw with index fingertip
  - Fist: end stroke; project tries to fit a straight line or circle to the stroke
  - OK: clear the canvas
- Right hand
  - Pinch: cycle colors
  - Fist: stop drawing for right hand (used to reset state)
  - OK: save canvas to `drawing_<timestamp>.png`
  - Move index fingertip into the top color bar to pick a specific color visually

Controls
- Press `Q` in the window to quit

## Requirements
- Python 3.8+ (3.10/3.11 recommended)
- Webcam (built-in or USB)
- OS: Windows / Linux / macOS (this README includes PowerShell examples for Windows)

Python packages (install with pip):

- opencv-python
- mediapipe
- numpy

## Quick install (Windows PowerShell)
Create a virtual environment (recommended) and install dependencies:

```powershell
python -m venv .venv
; .\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install opencv-python mediapipe numpy
```

If you get issues installing MediaPipe on Windows, consult MediaPipe's official docs — some Windows Python versions or CPU/GPU combinations may need specific wheels.

## Run
From the project folder (PowerShell):

```powershell
; .\.venv\Scripts\Activate.ps1  # if using the venv above
python main.py
```

When the webcam window appears you should see a color bar at the top and live hand landmarks. Use the gestures above to draw and interact.

## Output
- Saved images are written to the current working directory with names like `drawing_169xxxxxxx.png`.

## Troubleshooting & Tips
- If no camera is found, ensure no other application is locking the webcam and that `cv2.VideoCapture(0)` uses the correct device index for your system.
- Low FPS or lag: close other camera-using apps, reduce frame size in the code, or run on a machine with a faster CPU/GPU.
- Mediapipe errors during install: try installing a specific wheel compatible with your Python version or use conda. See https://google.github.io/mediapipe/getting_started/python.html
- If the gestures are not reliably detected, try adjusting the threshold constants in `main.py` (e.g., the pinch distance threshold or detection/tracking confidences passed to MediaPipe).

## Notes & Limitations
- The gesture detector in `main.py` is a lightweight heuristic — it's not a production-grade gesture classifier. It works well for clear hand poses but may misclassify ambiguous or fast movements.
- This demo draws on a fixed-size canvas (480×640). You can modify `canvas = np.zeros((480, 640, 3), dtype=np.uint8)` in `main.py` to change resolution.

## Contributing
Small improvements are welcome. Typical contributions:
- Improve gesture detection heuristics
- Add more gestures (erase, change brush size)
- Add a GUI for better control

Please open an issue or send a pull request with a clear description of what you changed and why.

## License
This project is provided as-is for experimentation and learning. Under the MIT Liscense
