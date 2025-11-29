import os
import numpy as np


def test_save_image(tmp_path):
    # Create a black image
    img = np.zeros((20, 20, 3), dtype=np.uint8)

    from webcam_app.storage import save_image

    out = save_image(img, folder=str(tmp_path))
    assert os.path.exists(out)
    assert out.endswith(".jpg")
