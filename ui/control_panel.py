"""Control panel — start/pause, reset, and mode indicator buttons."""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel,
)

from core.session import SessionMode


class ControlPanel(QWidget):
    """Bottom bar with the main action button and a reset button."""

    start_clicked = pyqtSignal()
    pause_clicked = pyqtSignal()
    reset_clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._running = False
        self._mode = SessionMode.WORK

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 10, 0, 20)
        layout.setSpacing(12)

        # ── main button ──
        self._main_btn = QPushButton("开始专注")
        self._main_btn.setFixedSize(160, 48)
        self._main_btn.setFont(QFont("Segoe UI", 14))
        self._main_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._main_btn.clicked.connect(self._on_main_click)
        self._main_btn.setObjectName("mainBtn")

        btn_row = QHBoxLayout()
        btn_row.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        btn_row.addWidget(self._main_btn)

        # ── reset ──
        self._reset_btn = QPushButton("跳过")
        self._reset_btn.setFixedSize(80, 36)
        self._reset_btn.setFont(QFont("Segoe UI", 11))
        self._reset_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._reset_btn.clicked.connect(self.reset_clicked.emit)
        self._reset_btn.setObjectName("resetBtn")

        reset_row = QHBoxLayout()
        reset_row.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        reset_row.addWidget(self._reset_btn)

        layout.addLayout(btn_row)
        layout.addLayout(reset_row)
        self.setLayout(layout)

    def set_running(self, running: bool):
        self._running = running
        self._update_label()

    def set_mode(self, mode: SessionMode):
        self._mode = mode
        self._update_label()

    def _update_label(self):
        if self._running:
            self._main_btn.setText("暂停")
        else:
            labels = {
                SessionMode.WORK: "开始专注",
                SessionMode.SHORT_BREAK: "开始休息",
                SessionMode.LONG_BREAK: "开始长休",
            }
            self._main_btn.setText(labels.get(self._mode, "开始"))

    def _on_main_click(self):
        if self._running:
            self.pause_clicked.emit()
        else:
            self.start_clicked.emit()
