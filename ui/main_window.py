import sys
from PyQt6.QtWidgets import QMainWindow, QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QGridLayout
from PyQt6.QtCore import Qt, QPoint, QRect
from PyQt6.QtGui import QCursor, QPalette, QColor

class CustomTitleBar(QWidget):
    """A custom title bar with window controls, styled for a dark theme."""
    def __init__(self, parent):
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
        self.title_label = QLabel("Licecap Clone")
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
        if self.parent_window.isMaximized():
            self.parent_window.showNormal()
        else:
            self.parent_window.showMaximized()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.start_pos = event.globalPosition().toPoint()
            self.parent_offset = self.parent_window.pos()
            self.moving = True

    def mouseMoveEvent(self, event):
        if self.moving:
            delta = event.globalPosition().toPoint() - self.start_pos
            self.parent_window.move(self.parent_offset + delta)

    def mouseReleaseEvent(self, event):
        self.moving = False

from ui.controls import ControlsWidget

class MainWindow(QMainWindow):
    """A frameless window with a custom frame and a transparent center."""
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setMinimumSize(500, 400) # Increased min size to fit controls

        container = QWidget()
        self.setCentralWidget(container)

        # The grid layout will form the frame and the central hole
        grid_layout = QGridLayout(container)
        grid_layout.setContentsMargins(0, 0, 0, 0)
        grid_layout.setSpacing(0)

        frame_color = QColor("#252526")
        frame_width = 32 # Increased bottom frame height to fit controls

        # (Row 0) Title Bar, spanning all 3 columns
        self.title_bar = CustomTitleBar(self)
        grid_layout.addWidget(self.title_bar, 0, 0, 1, 3)
        
        # (Row 1, Col 0) Left Frame
        left_frame = QWidget()
        left_frame.setAutoFillBackground(True)
        p = left_frame.palette()
        p.setColor(QPalette.ColorRole.Window, frame_color)
        left_frame.setPalette(p)
        grid_layout.addWidget(left_frame, 1, 0)

        # (Row 1, Col 1) This is the transparent hole. We don't add a widget here.

        # (Row 1, Col 2) Right Frame
        right_frame = QWidget()
        right_frame.setAutoFillBackground(True)
        p = right_frame.palette()
        p.setColor(QPalette.ColorRole.Window, frame_color)
        right_frame.setPalette(p)
        grid_layout.addWidget(right_frame, 1, 2)

        # (Row 2) Bottom Frame, which will contain the controls
        bottom_frame = QWidget()
        bottom_frame.setAutoFillBackground(True)
        p = bottom_frame.palette()
        p.setColor(QPalette.ColorRole.Window, frame_color)
        bottom_frame.setPalette(p)
        grid_layout.addWidget(bottom_frame, 2, 0, 1, 3)

        # Add controls to the bottom frame
        bottom_layout = QHBoxLayout(bottom_frame)
        self.controls = ControlsWidget()
        bottom_layout.addWidget(self.controls)

        # Set row/column sizes
        grid_layout.setRowStretch(1, 1) # Center row is stretchy
        grid_layout.setColumnStretch(1, 1) # Center col is stretchy

        grid_layout.setRowMinimumHeight(0, self.title_bar.height())
        grid_layout.setRowMinimumHeight(2, frame_width)
        grid_layout.setColumnMinimumWidth(0, 8) # Thinner side frames
        grid_layout.setColumnMinimumWidth(2, 8)

        # Resize logic
        self.grip_size = 8
        self.resizing = False
        self.setMouseTracking(True)

    # ... Resizing logic remains the same ...
    def _get_edge(self, pos):
        rect = self.rect()
        if not self.isMaximized():
            if pos.x() < self.grip_size and pos.y() < self.grip_size: return Qt.Corner.TopLeftCorner
            if pos.x() > rect.width() - self.grip_size and pos.y() < self.grip_size: return Qt.Corner.TopRightCorner
            if pos.x() < self.grip_size and pos.y() > rect.height() - self.grip_size: return Qt.Corner.BottomLeftCorner
            if pos.x() > rect.width() - self.grip_size and pos.y() > rect.height() - self.grip_size: return Qt.Corner.BottomRightCorner
            if pos.x() < self.grip_size: return Qt.Edge.LeftEdge
            if pos.x() > rect.width() - self.grip_size: return Qt.Edge.RightEdge
            if pos.y() < self.grip_size: return Qt.Edge.TopEdge
            if pos.y() > rect.height() - self.grip_size: return Qt.Edge.BottomEdge
        return None

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.resize_edge = self._get_edge(event.position().toPoint())
            if self.resize_edge:
                self.resizing = True
                self.resize_start_pos = event.globalPosition().toPoint()
                self.resize_start_geom = self.geometry()

    def mouseMoveEvent(self, event):
        if self.resizing:
            self._resize_window(event.globalPosition().toPoint())
        else:
            edge = self._get_edge(event.position().toPoint())
            if edge and not self.isMaximized():
                if edge in [Qt.Corner.TopLeftCorner, Qt.Corner.BottomRightCorner]: self.setCursor(QCursor(Qt.CursorShape.SizeFDiagCursor))
                elif edge in [Qt.Corner.TopRightCorner, Qt.Corner.BottomLeftCorner]: self.setCursor(QCursor(Qt.CursorShape.SizeBDiagCursor))
                elif edge in [Qt.Edge.LeftEdge, Qt.Edge.RightEdge]: self.setCursor(QCursor(Qt.CursorShape.SizeHorCursor))
                else: self.setCursor(QCursor(Qt.CursorShape.SizeVerCursor))
            else:
                self.unsetCursor()

    def mouseReleaseEvent(self, event):
        self.resizing = False

    def _resize_window(self, global_pos):
        delta = global_pos - self.resize_start_pos
        new_rect = QRect(self.resize_start_geom)
        if self.resize_edge == Qt.Edge.TopEdge: new_rect.setTop(new_rect.top() + delta.y())
        elif self.resize_edge == Qt.Edge.BottomEdge: new_rect.setBottom(new_rect.bottom() + delta.y())
        elif self.resize_edge == Qt.Edge.LeftEdge: new_rect.setLeft(new_rect.left() + delta.x())
        elif self.resize_edge == Qt.Edge.RightEdge: new_rect.setRight(new_rect.right() + delta.x())
        elif self.resize_edge == Qt.Corner.TopLeftCorner: new_rect.setTopLeft(self.resize_start_geom.topLeft() + delta)
        elif self.resize_edge == Qt.Corner.TopRightCorner: new_rect.setTopRight(self.resize_start_geom.topRight() + delta)
        elif self.resize_edge == Qt.Corner.BottomLeftCorner: new_rect.setBottomLeft(self.resize_start_geom.bottomLeft() + delta)
        elif self.resize_edge == Qt.Corner.BottomRightCorner: new_rect.setBottomRight(self.resize_start_geom.bottomRight() + delta)

        if new_rect.width() >= self.minimumWidth() and new_rect.height() >= self.minimumHeight():
            self.setGeometry(new_rect)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    win = MainWindow()
    win.resize(600, 500)
    win.show()
    sys.exit(app.exec())