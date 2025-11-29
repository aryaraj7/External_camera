# Webcam Capture — Python desktop app (Tkinter + OpenCV)

This is a simple desktop app that opens a GUI with two buttons (YES / NO). Clicking YES captures a photo from your webcam and saves it to `webcam_app/captured_images`. You can choose between built-in and external USB cameras using a dropdown selector.

## Contents
- `webcam_app/gui.py` — Tkinter UI with live preview and camera selector
- `webcam_app/camera.py` — capture helper (auto-detect cameras, warm-up frames, brightness correction)
- `webcam_app/storage.py` — saves images to disk
- `main.py` — small launcher that runs the package

## Quick start

1. Open Terminal and change to the project directory:

```bash
cd "/Users/macbook/Documents/Intership/camara accs "
```

2. Create and activate a virtual environment and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. Run the app:

```bash
python -m webcam_app.main
```

Or run the convenience launcher:

```bash
python main.py
```

## Features

### Live preview
- The app shows a live camera preview in the window before you click YES. This helps you frame the shot and confirm focus/exposure.
- When you click YES, the preview frame is saved; if the preview is not available the app falls back to taking a new capture.

### Camera device selector
- The app automatically detects all available cameras (built-in and external USB).
- A dropdown at the top lets you switch between cameras. When you select a different camera, the preview automatically switches.
- Device 0 is typically the built-in camera; devices 1+ are external USB cameras.

### Automatic quality improvements
- Warm-up frames: the app discards a few initial frames so the camera can adjust exposure and autofocus.
- Auto-adjust: very dark frames are brightened automatically using HSV scaling.

### Button colors
- YES button: green
- NO button: red

## Testing

Run the unit tests (pytest):

```bash
pip install pytest
python -m pytest -q
```

## Troubleshooting: dark or out-of-focus photos

- **Lighting**: the most effective fix is to add more light. Webcams rely on sufficient illumination for exposure and focus.
- **Lens**: clean the camera lens and ensure it's not obstructed.
- **Warmup**: the app already discards a few initial frames so the camera can adjust exposure; run the app and wait a moment before clicking YES if needed.
- **Camera selection**: try switching to an external USB camera via the dropdown if available — external cameras often have better autofocus and sensor quality.
- **Process identity**: on macOS, permissions and camera behavior are tied to the calling executable. Run consistently from the same interpreter (e.g., your venv) or package the app into a macOS bundle to improve consistent behavior.
- **Focus**: most built-in webcams have limited programmable focus controls. If images are consistently out of focus:
  - try moving closer to the camera,
  - try a different camera (external USB webcam usually performs better), or
  - check camera settings in other camera apps to confirm autofocus works there.
