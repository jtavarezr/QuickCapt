import time
from pathlib import Path
from mss import mss
from PIL import Image
from PyQt6.QtCore import QRect


class ScreenshotTaker:
    """
    Handles taking and saving screenshots of a specified area.
    """

    def __init__(self):
        pass

    def take_screenshot(self, capture_rect: QRect, filename: str, format: str):
        """
        Captures a single screenshot and saves it to the specified file.

        Args:
            capture_rect (QRect): The screen area to capture.
            filename (str): The full path and name of the file to save.
            format (str): The output format (e.g., 'PNG', 'JPG').
        """
        with mss() as sct:
            # Capture frame
            sct_img = sct.grab(
                {
                    "top": capture_rect.y(),
                    "left": capture_rect.x(),
                    "width": capture_rect.width(),
                    "height": capture_rect.height(),
                }
            )
            # Convert to PIL Image
            img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")

            # Save the image
            img.save(filename, format.upper())

    def generate_quick_filename(self, format: str = "png") -> str:
        """
        Generates a timestamped filename for quick screenshots.

        Args:
            format (str): The desired file extension (e.g., 'png', 'jpg').

        Returns:
            str: A generated filename like 'QuickCap_Screenshot_YYYYMMDD_HHMMSS.png'.
        """
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        return f"QuickCap_Screenshot_{timestamp}.{format.lower()}"

    def get_default_screenshot_dir(self) -> Path:
        """
        Determines a default directory for quick screenshots (e.g., user's Pictures folder).

        Returns:
            Path: The path to the default screenshot directory.
        """
        # This is a common way to get the user's home directory
        home_dir = Path.home()
        # Try to find a standard 'Pictures' directory
        pictures_dir = home_dir / "Pictures"
        if pictures_dir.is_dir():
            return pictures_dir

        # Fallback to home directory if 'Pictures' doesn't exist
        return home_dir
