"""camera.py

Provides a simple helper to capture a single frame from the system webcam using OpenCV.

Note: In environments without a camera the function will return None.
"""

from typing import Optional, List
import time
import cv2
import numpy as np


def detect_available_cameras(max_index: int = 10) -> List[int]:
    """Scan for available camera devices by attempting to open each index.
    
    Returns a list of usable camera indices (0 = built-in, 1+ = typically external USB).
    """
    available = []
    for i in range(max_index):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            available.append(i)
            cap.release()
            time.sleep(0.1)  # small delay between attempts
        else:
            cap.release()
    return available


def _brighten_if_dark(frame: "numpy.ndarray", target_mean: float = 80.0) -> "numpy.ndarray":
    """If the frame is very dark, attempt a simple brightness increase using HSV scaling.

    This is a fallback for low-light captures when the camera/OS doesn't expose exposure controls.
    """
    try:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        mean = float(np.mean(gray))
    except Exception:
        return frame

    if mean >= target_mean:
        return frame

    # compute scale required to increase mean to target_mean (simple heuristic)
    if mean <= 1.0:
        scale = 1.0
    else:
        scale = min(3.0, target_mean / (mean + 1e-8))

    # convert to HSV, scale V channel, then convert back
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[:, :, 2] = np.clip(hsv[:, :, 2] * scale, 0, 255)
    adjusted = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    return adjusted


def capture_image(camera_index: int = 0, max_attempts: int = 5, warmup_frames: int = 5, auto_adjust: bool = True) -> Optional["numpy.ndarray"]:
    """Try to capture a single image from the camera.

    Optional behaviour:
    - warmup_frames: discard a number of initial frames to give the camera time to adjust exposure/auto-focus
    - auto_adjust: if the final frame is very dark, apply a simple brightness correction

    Returns the image as a numpy.ndarray on success or None on failure.
    """
    cap = cv2.VideoCapture(camera_index)
    try:
        if not cap.isOpened():
            # try to open explicitly
            cap.open(camera_index)
        # Give the camera a moment to adjust exposure/focus by reading a few frames
        for _ in range(max(0, warmup_frames)):
            # read and discard
            cap.read()
            # small pause helps some devices
            time.sleep(0.05)

        # Try to enable autofocus if supported (best-effort)
        try:
            # many backends ignore unsupported properties
            # CAP_PROP_AUTOFOCUS is commonly available on some systems
            cap.set(cv2.CAP_PROP_AUTOFOCUS, 1)
        except Exception:
            pass

        attempts = 0
        while attempts < max_attempts:
            attempts += 1
            ret, frame = cap.read()
            if ret and frame is not None:
                # If the frame looks dark, try a simple auto-adjust fallback
                if auto_adjust:
                    try:
                        frame = _brighten_if_dark(frame)
                    except Exception:
                        # if anything goes wrong, just return raw frame
                        pass

                return frame

        return None
    finally:
        try:
            cap.release()
        except Exception:
            pass
