from PyQt6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel, QSpinBox, QLineEdit
from PyQt6.QtCore import Qt

class ControlsWidget(QWidget):
    """A widget containing the recording controls (record, FPS, filename, etc.)."""
    def __init__(self, parent=None):
        super().__init__(parent)

        # Use a horizontal layout
        layout = QHBoxLayout(self)
        layout.setContentsMargins(5, 0, 5, 0)
        layout.setSpacing(10)

        # --- Styles ---
        self.setStyleSheet("""
            QLabel { color: #cccccc; }
            QSpinBox { 
                background-color: #3c3c3c; 
                color: #cccccc; 
                border: 1px solid #555555; 
                border-radius: 3px; 
                padding: 2px;
            }
            QLineEdit {
                background-color: #3c3c3c; 
                color: #cccccc; 
                border: 1px solid #555555; 
                border-radius: 3px;
                padding: 2px;
            }
            QPushButton {
                background-color: #0e639c;
                color: white;
                border: none;
                border-radius: 3px;
                padding: 5px 10px;
            }
            QPushButton:hover {
                background-color: #1c72b2;
            }
        """)

        # --- Widgets ---
        self.record_button = QPushButton("Record")

        fps_label = QLabel("FPS:")
        self.fps_spinbox = QSpinBox()
        self.fps_spinbox.setRange(1, 60)
        self.fps_spinbox.setValue(15)
        self.fps_spinbox.setFixedWidth(50)

        file_label = QLabel("File:")
        self.file_input = QLineEdit("recording.gif")
        self.file_input.setFixedWidth(120)

        # Add a stretch to push duration to the right
        layout.addStretch()

        self.duration_label = QLabel("00:00")

        # --- Add widgets to layout ---
        layout.addWidget(self.record_button)
        layout.addWidget(fps_label)
        layout.addWidget(self.fps_spinbox)
        layout.addWidget(file_label)
        layout.addWidget(self.file_input)
        layout.addStretch()
        layout.addWidget(self.duration_label)
