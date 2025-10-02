import time
import numpy as np
import cv2
from mss import mss
from PIL import Image
from PyQt6.QtCore import QObject, pyqtSignal, QRect


class Recorder(QObject):
    """
    Handles the screen recording logic in a separate thread to prevent UI freezing.

    Captures frames from a specified screen area using mss, collects them, and
    then saves them to a file (GIF or MP4) upon stopping.

    Signals:
        duration_updated (str): Emitted every second with the formatted recording time.
        finished (): Emitted when the recording and saving process is complete.
    """

    duration_updated = pyqtSignal(str)
    finished = pyqtSignal()

    def __init__(
        self, capture_rect: QRect, fps: int, output_filename: str, format: str
    ):
        """
        Initializes the Recorder.

        Args:
            capture_rect (QRect): The rectangle defining the screen area to capture.
            fps (int): The target frames per second for the recording.
            output_filename (str): The path and name of the file to save.
            format (str): The output format, either 'GIF' or 'MP4'.
        """
        super().__init__()
        self.capture_rect = {
            "top": capture_rect.y(),
            "left": capture_rect.x(),
            "width": capture_rect.width(),
            "height": capture_rect.height(),
        }
        self.fps = fps
        self.output_filename = output_filename
        self.format = format

        self.frames = []
        self.is_recording = False
        self.is_paused = False
        self.start_time = 0

    def run(self):
        """
        Main recording loop. This method is intended to be run in a QThread.

        Continuously grabs frames, stores them, and manages the recording timing
        until `stop()` is called.
        """
        self.is_recording = True
        self.start_time = time.time()

        with mss() as sct:
            while self.is_recording:
                if not self.is_paused:
                    shot_time = time.time()

                    # Capture frame
                    img = sct.grab(self.capture_rect)
                    self.frames.append(
                        Image.frombytes("RGB", img.size, img.bgra, "raw", "BGRX")
                    )

                    # Update duration
                    elapsed = int(time.time() - self.start_time)
                    mins, secs = divmod(elapsed, 60)
                    self.duration_updated.emit(f"{mins:02d}:{secs:02d}")

                    # Sleep to maintain FPS
                    sleep_duration = (1 / self.fps) - (time.time() - shot_time)
                    if sleep_duration > 0:
                        time.sleep(sleep_duration)
                else:
                    # If paused, sleep briefly to avoid a busy loop
                    time.sleep(0.1)

        self._save_recording()
        self.finished.emit()

    def stop(self):
        """Stops the recording loop gracefully."""
        self.is_recording = False

    def toggle_pause(self):
        """Pauses or resumes the recording."""
        self.is_paused = not self.is_paused

    def _save_recording(self):
        """
        Saves the captured frames to a file based on the selected format.
        This method is called internally after the recording loop finishes.
        """
        if not self.frames:
            print("No frames captured.")
            return

        print(f"Saving to {self.output_filename} in {self.format} format...")

        if self.format == "GIF":
            self.frames[0].save(
                self.output_filename,
                save_all=True,
                append_images=self.frames[1:],
                duration=1000 // self.fps,
                loop=0,
                optimize=True,
            )
        elif self.format == "MP4":
            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            height, width, _ = np.array(self.frames[0]).shape
            video_writer = cv2.VideoWriter(
                self.output_filename, fourcc, self.fps, (width, height)
            )

            for frame in self.frames:
                # Convert PIL image to NumPy array (OpenCV format)
                np_frame = np.array(frame)
                # Convert RGB to BGR
                bgr_frame = cv2.cvtColor(np_frame, cv2.COLOR_RGB2BGR)
                video_writer.write(bgr_frame)

            video_writer.release()

        print("Save complete.")
