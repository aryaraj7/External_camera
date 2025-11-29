"""Simple storage helper to save images to disk."""

import os
import time
from typing import Optional
import cv2


def save_image(image, folder: Optional[str] = None) -> str:
    """Save a BGR image (numpy array) to disk.

    Args:
        image: numpy array (BGR format as returned by OpenCV)
        folder: optional path to a folder. If not provided, defaults to package's captured_images.

    Returns the absolute path to the saved file.
    """
    base_dir = os.path.dirname(__file__)
    if folder is None:
        folder = os.path.join(base_dir, "captured_images")

    os.makedirs(folder, exist_ok=True)

    timestamp = time.strftime("%Y%m%d_%H%M%S")
    filename = f"photo_{timestamp}.jpg"
    out_path = os.path.join(folder, filename)

    success = cv2.imwrite(out_path, image)
    if not success:
        raise IOError("Failed to write image to disk")

    return os.path.abspath(out_path)
