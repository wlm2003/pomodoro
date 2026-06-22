"""Circular progress ring + countdown digits display."""

from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QPainter, QFont, QColor, QPen, QFontDatabase
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel

from core.session import SessionMode

# Color palettes per mode
PALETTE = {
    SessionMode.WORK: {
        "ring_bg": QColor(60, 60, 70),
        "ring_fg": QColor(239, 83, 80),      # red
        "text": QColor(255, 255, 255),
        "label": "专注",
    },
    SessionMode.SHORT_BREAK: {
        "ring_bg": QColor(60, 70, 60),
        "ring_fg": QColor(102, 187, 106),     # green
        "text": QColor(200, 230, 200),
        "label": "短休息",
    },
    SessionMode.LONG_BREAK: {
        "ring_bg": QColor(50, 60, 70),
        "ring_fg": QColor(66, 165, 245),      # blue
        "text": QColor(180, 210, 240),
        "label": "长休息",
    },
}


class TimerDisplay(QWidget):
    """Widget that paints a circular progress ring and the MM:SS digits."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(280, 320)
        self._mode = SessionMode.WORK
        self._progress = 0.0          # 0 → 1
        self._time_text = "25:00"
        self._work_count = 1          # current tomato index (1-based)

    def update_state(self, mode: SessionMode, progress: float, remaining_seconds: int,
                     work_count: int = 1):
        self._mode = mode
        self._progress = max(0.0, min(1.0, progress))
        self._time_text = f"{remaining_seconds // 60:02d}:{remaining_seconds % 60:02d}"
        self._work_count = work_count
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        palette = PALETTE[self._mode]

        w = self.width()
        h = self.height()
        ring_size = min(w, h) - 60
        ring_x = (w - ring_size) / 2.0
        ring_y = 20
        ring_rect = QRectF(ring_x, ring_y, ring_size, ring_size)
        pen_width = 10.0

        # ── background ring ──
        p.setPen(QPen(palette["ring_bg"], pen_width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawArc(ring_rect, 90 * 16, -360 * 16)

        # ── progress arc ──
        if self._progress > 0:
            p.setPen(QPen(palette["ring_fg"], pen_width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            span = int(-self._progress * 360 * 16)
            p.drawArc(ring_rect, 90 * 16, span)

        # ── time text ──
        font = QFont("Segoe UI", 48, QFont.Weight.Light)
        p.setFont(font)
        p.setPen(palette["text"])
        p.drawText(ring_rect, Qt.AlignmentFlag.AlignCenter, self._time_text)

        # ── mode label ──
        label_font = QFont("Segoe UI", 13)
        p.setFont(label_font)
        p.setPen(QColor(160, 160, 170))
        label_rect = QRectF(0, ring_y + ring_size + 6, w, 24)
        current_mode_label = palette["label"]
        p.drawText(label_rect, Qt.AlignmentFlag.AlignHCenter, current_mode_label)

        # ── tomato dots ──
        dot_y = ring_y + ring_size + 36
        p.setPen(Qt.PenStyle.NoPen)
        for i in range(4):
            dot_x = w / 2.0 - 30 + i * 20
            if i < self._work_count % 4 or (self._work_count % 4 == 0 and i == 3):
                p.setBrush(palette["ring_fg"])
            else:
                p.setBrush(QColor(80, 80, 90))
            p.drawEllipse(QRectF(dot_x, dot_y, 10, 10))

        p.end()
