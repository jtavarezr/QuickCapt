import cv2
from PyQt6.QtCore import QRect
from PIL import Image

from core.recorder import Recorder


def test_recorder_saves_gif(tmp_path):
    """
    Tests if the recorder correctly saves a list of frames as a GIF file.

    Args:
        tmp_path: A pytest fixture that provides a temporary directory path.
    """
    # 1. Setup
    output_filename = tmp_path / "test.gif"
    recorder = Recorder(QRect(0, 0, 10, 10), 10, str(output_filename), "GIF")

    # 2. Create fake frames
    recorder.frames = [
        Image.new("RGB", (10, 10), color=c) for c in ["red", "green", "blue"]
    ]

    # 3. Execute
    recorder._save_recording()

    # 4. Assert
    assert output_filename.exists(), "Output file was not created."
    with Image.open(output_filename) as img:
        assert img.format == "GIF"
        assert img.n_frames == 3


def test_recorder_saves_mp4(tmp_path):
    """Tests if the recorder correctly saves a list of frames as an MP4 file."""
    # 1. Setup
    output_filename = tmp_path / "test.mp4"
    recorder = Recorder(QRect(0, 0, 10, 10), 10, str(output_filename), "MP4")

    # 2. Create fake frames
    recorder.frames = [
        Image.new("RGB", (10, 10), color=c) for c in ["red", "green", "blue"]
    ]

    # 3. Execute
    recorder._save_recording()

    # 4. Assert
    assert output_filename.exists(), "Output file was not created."

    # Verify the created file is a valid video
    cap = cv2.VideoCapture(str(output_filename))
    assert cap.isOpened(), "Could not open saved MP4 file."
    assert int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) == 3
    cap.release()


def test_recorder_toggle_pause():
    """Tests the state change of the is_paused flag."""
    recorder = Recorder(QRect(0, 0, 10, 10), 10, "test.gif", "GIF")
    assert not recorder.is_paused, "Recorder should not be paused initially."

    recorder.toggle_pause()
    assert recorder.is_paused, "toggle_pause() did not set state to paused."

    recorder.toggle_pause()
    assert not recorder.is_paused, "toggle_pause() did not resume from paused state."


def test_recorder_stop():
    """Tests the state change of the is_recording flag."""
    recorder = Recorder(QRect(0, 0, 10, 10), 10, "test.gif", "GIF")
    recorder.is_recording = True  # Manually set state

    recorder.stop()
    assert not recorder.is_recording, "stop() did not set is_recording to False."
