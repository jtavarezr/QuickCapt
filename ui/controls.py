from PyQt6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel, QSpinBox
from PyQt6.QtCore import Qt

class ControlsWidget(QWidget):
    """A widget containing the recording controls (record, FPS, etc.)."""
    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(5, 0, 5, 0)
        layout.setSpacing(10)

        self.setStyleSheet("""/* Style unchanged */""")

        self.record_button = QPushButton("Record")
        self.pause_button = QPushButton("Pause")
        self.pause_button.hide()

        fps_label = QLabel("FPS:")
        self.fps_spinbox = QSpinBox()
        self.fps_spinbox.setRange(1, 60)
        self.fps_spinbox.setValue(15)
        self.fps_spinbox.setFixedWidth(50)

        layout.addStretch()
        self.duration_label = QLabel("00:00")

        layout.addWidget(self.record_button)
        layout.addWidget(self.pause_button)
        layout.addWidget(fps_label)
        layout.addWidget(self.fps_spinbox)
        layout.addStretch()
        layout.addWidget(self.duration_label)
