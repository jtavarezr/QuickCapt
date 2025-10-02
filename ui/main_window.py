from PyQt6.QtWidgets import (
    QMainWindow,
    QApplication,
    QWidget,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QGridLayout,
    QMessageBox,
    QFileDialog,
)
from PyQt6.QtCore import Qt, QRect, QThread, QTimer, QSettings
from PyQt6.QtGui import QPalette, QColor
from ui.controls import ControlsWidget
from core.recorder import Recorder
from core.screenshot import ScreenshotTaker
from ui.settings_dialog import SettingsDialog
from pathlib import Path


class CustomTitleBar(QWidget):
    """
    A custom title bar widget that provides window controls (minimize, maximize, close)
    and allows moving the main window by dragging.
    """

    def __init__(self, parent):
        """
        Initializes the title bar.

        Args:
            parent (QWidget): The parent window, which this title bar will control.
        """
        super().__init__(parent)
        self.parent_window = parent
        self.setFixedHeight(32)

        # Force solid background
        self.setAutoFillBackground(True)
        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor("#252526"))
        self.setPalette(palette)
        self.setStyleSheet("color: #cccccc;")

        # Main layout
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 0, 0, 0)
        layout.setSpacing(0)

        # Title Label
        self.title_label = QLabel("QuickCap")
        self.title_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        layout.addWidget(self.title_label)
        layout.addStretch()

        # Buttons
        btn_style = """
            QPushButton { border: none; background-color: transparent; font-size: 16px; width: 40px; height: 32px; }
            QPushButton:hover { background-color: #4a4a4a; }
            QPushButton#close_btn:hover { background-color: #e81123; }
        """

        self.minimize_btn = QPushButton("—")
        self.maximize_btn = QPushButton("□")
        self.close_btn = QPushButton("✕")
        self.close_btn.setObjectName("close_btn")

        self.minimize_btn.setStyleSheet(btn_style)
        self.maximize_btn.setStyleSheet(btn_style)
        self.close_btn.setStyleSheet(btn_style)

        self.minimize_btn.clicked.connect(parent.showMinimized)
        self.maximize_btn.clicked.connect(self.toggle_maximize)
        self.close_btn.clicked.connect(parent.close)

        layout.addWidget(self.minimize_btn)
        layout.addWidget(self.maximize_btn)
        layout.addWidget(self.close_btn)

    def toggle_maximize(self):
        """Toggles the main window between maximized and normal states."""
        if self.parent_window.isMaximized():
            self.parent_window.showNormal()
        else:
            self.parent_window.showMaximized()

    def mousePressEvent(self, event):
        """Captures mouse press events to initiate window moving."""
        if event.button() == Qt.MouseButton.LeftButton:
            self.start_pos = event.globalPosition().toPoint()
            self.parent_offset = self.parent_window.pos()
            self.moving = True

    def mouseMoveEvent(self, event):
        """Moves the parent window if a drag is in progress."""
        if self.moving:
            delta = event.globalPosition().toPoint() - self.start_pos
            self.parent_window.move(self.parent_offset + delta)

    def mouseReleaseEvent(self, event):
        """Stops the window moving session."""
        self.moving = False


class MainWindow(QMainWindow):
    """
    The main application window.

    It's a frameless window that uses a custom-drawn frame and a grid layout
    to create a "stencil" effect with a transparent center. It handles the core
    application logic, including starting/stopping recordings and managing UI state.
    """

    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setMinimumSize(500, 400)

        self.recorder = None
        self.recorder_thread = None
        self.is_paused = False
        self.screenshot_taker = ScreenshotTaker()
        self.app_settings = QSettings("QuickCap", "QuickCap")

        # --- UI Elements for Blinking Effect ---
        self.frame_color = QColor("#252526")
        self.blink_color = QColor("#7a2b23")
        self.blink_timer = QTimer(self)
        self.blink_timer.timeout.connect(self.toggle_border_color)
        self.is_blinking = False

        # --- Main Layout ---
        container = QWidget()
        self.setCentralWidget(container)
        grid_layout = QGridLayout(container)
        grid_layout.setContentsMargins(0, 0, 0, 0)
        grid_layout.setSpacing(0)

        frame_width = 32
        self.title_bar = CustomTitleBar(self)
        self.left_frame = self._create_frame_widget()
        self.right_frame = self._create_frame_widget()
        self.bottom_frame = self._create_frame_widget()

        grid_layout.addWidget(self.title_bar, 0, 0, 1, 3)
        grid_layout.addWidget(self.left_frame, 1, 0)
        grid_layout.addWidget(self.right_frame, 1, 2)
        grid_layout.addWidget(self.bottom_frame, 2, 0, 1, 3)

        bottom_layout = QHBoxLayout(self.bottom_frame)
        self.controls = ControlsWidget()
        bottom_layout.addWidget(self.controls)

        grid_layout.setRowStretch(1, 1)
        grid_layout.setColumnStretch(1, 1)
        grid_layout.setRowMinimumHeight(0, self.title_bar.height())
        grid_layout.setRowMinimumHeight(2, frame_width)
        grid_layout.setColumnMinimumWidth(0, 8)
        grid_layout.setColumnMinimumWidth(2, 8)

        # --- Resize Logic Setup ---
        self.grip_size = 8
        self.resizing = False
        self.setMouseTracking(True)

        # --- Connections ---
        self.controls.record_button.clicked.connect(self.toggle_recording)
        self.controls.pause_button.clicked.connect(self.toggle_pause_recording)
        self.controls.screenshot_button.clicked.connect(
            lambda: self.take_screenshot_manual()
        )
        self.controls.quick_screenshot_button.clicked.connect(
            lambda: self.take_screenshot_quick()
        )
        self.controls.settings_button.clicked.connect(self.open_settings_dialog)

    def _create_frame_widget(self):
        widget = QWidget()
        widget.setAutoFillBackground(True)
        p = widget.palette()
        p.setColor(QPalette.ColorRole.Window, self.frame_color)
        widget.setPalette(p)
        return widget

    def set_frame_color(self, color: QColor):
        for frame in [self.left_frame, self.right_frame, self.bottom_frame]:
            p = frame.palette()
            p.setColor(QPalette.ColorRole.Window, color)
            frame.setPalette(p)
        p = self.title_bar.palette()
        p.setColor(QPalette.ColorRole.Window, color)
        self.title_bar.setPalette(p)

    def toggle_border_color(self):
        if self.is_blinking:
            self.set_frame_color(self.frame_color)
        else:
            self.set_frame_color(self.blink_color)
        self.is_blinking = not self.is_blinking

    def get_capture_rect(self):
        grid_layout = self.centralWidget().layout()
        center_cell_rect = grid_layout.cellRect(1, 1)
        global_pos = self.mapToGlobal(center_cell_rect.topLeft())
        return QRect(global_pos, center_cell_rect.size())

    def set_controls_enabled(self, enabled: bool):
        self.controls.fps_spinbox.setEnabled(enabled)
        self.title_bar.maximize_btn.setEnabled(enabled)
        self.controls.screenshot_button.setEnabled(enabled)
        self.controls.quick_screenshot_button.setEnabled(enabled)
        self.resizing_enabled = enabled  # Prevent resizing while recording

    def toggle_recording(self):
        if self.recorder is None:
            # --- Start recording: First, open save file dialog ---
            file_filter = "Animated GIF (*.gif);;MPEG-4 Video (*.mp4)"
            filename, selected_filter = QFileDialog.getSaveFileName(
                self, "Save Recording", "recording.gif", file_filter
            )

            if not filename:
                # User cancelled the dialog
                return

            # Determine format from the selected filter
            format = "GIF" if "*.gif" in selected_filter else "MP4"

            self.set_controls_enabled(False)
            self.controls.record_button.setText("Stop")
            self.controls.record_button.setStyleSheet("background-color: #c42b1c;")
            self.controls.pause_button.show()
            self.blink_timer.start(500)

            capture_rect = self.get_capture_rect()
            self.recorder = Recorder(
                capture_rect,
                self.controls.fps_spinbox.value(),
                filename,  # Use filename from dialog
                format,  # Use format from dialog
            )
            self.recorder_thread = QThread()
            self.recorder.moveToThread(self.recorder_thread)

            self.recorder.duration_updated.connect(self.controls.duration_label.setText)
            self.recorder_thread.started.connect(self.recorder.run)
            self.recorder.finished.connect(self.recorder_thread.quit)
            self.recorder.finished.connect(self.recorder.deleteLater)
            self.recorder_thread.finished.connect(self.recorder_thread.deleteLater)
            self.recorder_thread.finished.connect(
                lambda: self.on_recording_finished(filename)
            )

            self.recorder_thread.start()
        else:
            # --- Stop recording ---
            self.recorder.stop()
            self.blink_timer.stop()
            self.set_frame_color(self.frame_color)  # Reset color immediately

    def toggle_pause_recording(self):
        if self.recorder is None:
            return
        self.is_paused = not self.is_paused
        self.recorder.toggle_pause()
        if self.is_paused:
            self.controls.pause_button.setText("Resume")
            self.blink_timer.stop()
            self.set_frame_color(self.frame_color)  # Solid border when paused
        else:
            self.controls.pause_button.setText("Pause")
            self.blink_timer.start(500)  # Resume blinking

    def on_recording_finished(self, filename):
        """Resets the UI after recording is finished."""
        self.set_controls_enabled(True)
        self.controls.record_button.setText("Record")
        self.controls.record_button.setStyleSheet("background-color: #0e639c;")
        self.controls.duration_label.setText("00:00")
        self.controls.pause_button.hide()
        self.is_paused = False
        self.recorder = None
        self.recorder_thread = None
        QMessageBox.information(self, "Success", f"Recording saved to {filename}")

    def _screenshot_feedback(self):
        self.set_frame_color(self.blink_color)  # Blink red
        QTimer.singleShot(
            200, lambda: self.set_frame_color(self.frame_color)
        )  # Revert after 200ms

    def take_screenshot_manual(self):
        capture_rect = self.get_capture_rect()
        if capture_rect.isEmpty():
            QMessageBox.warning(self, "Warning", "Capture area is too small.")
            return

        file_filter = "PNG Image (*.png);;JPEG Image (*.jpg *.jpeg)"
        filename, selected_filter = QFileDialog.getSaveFileName(
            self, "Save Screenshot", "screenshot.png", file_filter
        )

        if not filename:
            return  # User cancelled

        format = "PNG" if "*.png" in selected_filter else "JPEG"

        try:
            self.screenshot_taker.take_screenshot(capture_rect, filename, format)
            self._screenshot_feedback()  # Visual feedback instead of dialog
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save screenshot: {e}")

    def take_screenshot_quick(self):
        capture_rect = self.get_capture_rect()
        if capture_rect.isEmpty():
            QMessageBox.warning(self, "Warning", "Capture area is too small.")
            return

        try:
            default_dir = self.app_settings.value(
                "screenshot/default_folder",
                str(self.screenshot_taker.get_default_screenshot_dir()),
            )
            filename = Path(
                default_dir
            ) / self.screenshot_taker.generate_quick_filename("png")

            self.screenshot_taker.take_screenshot(capture_rect, str(filename), "PNG")
            self._screenshot_feedback()  # Visual feedback instead of dialog
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save quick screenshot: {e}")

    def open_settings_dialog(self):
        settings_dialog = SettingsDialog(self)
        settings_dialog.settings_changed.connect(self.update_settings)
        settings_dialog.exec()

    def update_settings(self):
        # This method can be expanded if more settings are added
        # For now, it just ensures the main window is aware settings might have changed
        pass

    def _screenshot_feedback(self):
        self.set_frame_color(self.blink_color)  # Blink red
        QTimer.singleShot(
            200, lambda: self.set_frame_color(self.frame_color)
        )  # Revert after 200ms


if __name__ == "__main__":
    import sys

    app = QApplication(sys.argv)
    win = MainWindow()
    win.resize(600, 500)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    import sys

    app = QApplication(sys.argv)
    win = MainWindow()
    win.resize(600, 500)
    win.show()
    sys.exit(app.exec())
