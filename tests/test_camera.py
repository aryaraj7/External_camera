import numpy as np


class DummyCap:
    def __init__(self, idx=0):
        self.idx = idx

    def isOpened(self):
        return True

    def open(self, idx):
        return True

    def read(self):
        # return a small dummy image
        return True, np.zeros((8, 8, 3), dtype=np.uint8)

    def release(self):
        return True


def test_capture_image_monkeypatched(monkeypatch):
    import webcam_app.camera as camera

    # Replace the package's VideoCapture implementation with our DummyCap
    monkeypatch.setattr('webcam_app.camera.cv2.VideoCapture', lambda idx=0: DummyCap(idx), raising=True)

    img = camera.capture_image()
    assert img is not None
    assert img.shape == (8, 8, 3)
