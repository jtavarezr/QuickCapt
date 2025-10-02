from PyQt6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QDialogButtonBox,
    QFileDialog,
)
from PyQt6.QtCore import QSettings, pyqtSignal
import os


class SettingsDialog(QDialog):
    """
    A dialog for managing application settings, such as the default screenshot directory.
    """

    settings_changed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("QuickCap Settings")
        self.setMinimumWidth(400)

        self.settings = QSettings("QuickCap", "QuickCap")  # Org name, App name

        main_layout = QVBoxLayout(self)

        # --- Default Screenshot Path Setting ---
        path_layout = QHBoxLayout()
        path_label = QLabel("Default Screenshot Folder:")
        self.path_input = QLineEdit()
        self.path_input.setReadOnly(True)  # User selects via browse button
        self.browse_button = QPushButton("Browse...")
        self.browse_button.clicked.connect(self._browse_folder)

        path_layout.addWidget(path_label)
        path_layout.addWidget(self.path_input)
        path_layout.addWidget(self.browse_button)

        main_layout.addLayout(path_layout)
        main_layout.addStretch()

        # --- Dialog Buttons ---
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        main_layout.addWidget(button_box)

        self._load_settings()
        self.setStyleSheet(
            """
            QDialog { background-color: #252526; color: #cccccc; }
            QLabel { color: #cccccc; }
            QLineEdit { background-color: #3c3c3c; color: #cccccc; border: 1px solid #555555; border-radius: 3px; padding: 2px; }
            QPushButton { background-color: #0e639c; color: white; border: none; border-radius: 3px; padding: 5px 10px; }
            QPushButton:hover { background-color: #1c72b2; }
            QDialogButtonBox QPushButton { min-width: 80px; }
        """
        )

    def _browse_folder(self):
        current_path = (
            self.path_input.text()
            if self.path_input.text()
            else str(os.path.expanduser("~/"))
        )
        folder = QFileDialog.getExistingDirectory(
            self, "Select Default Screenshot Folder", current_path
        )
        if folder:
            self.path_input.setText(folder)

    def _load_settings(self):
        default_path = self.settings.value(
            "screenshot/default_folder", str(os.path.expanduser("~/Pictures"))
        )
        self.path_input.setText(default_path)

    def _save_settings(self):
        self.settings.setValue("screenshot/default_folder", self.path_input.text())
        self.settings_changed.emit()

    def accept(self):
        self._save_settings()
        super().accept()

    def get_default_screenshot_folder(self) -> str:
        return self.path_input.text()
