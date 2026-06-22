"""Statistics dialog — daily/weekly Pomodoro counts."""

from PyQt6.QtCore import Qt, QRectF
from PyQt6.QtGui import QPainter, QColor, QFont, QPen
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QWidget, QFrame,
)

from core import stats


class _BarChart(QWidget):
    """Simplistic 7-day bar chart drawn with QPainter."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(280, 160)
        self._data: list[tuple[str, int]] = []

    def set_data(self, data: list[tuple[str, int]]):
        self._data = data
        self.update()

    def paintEvent(self, event):
        if not self._data:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()
        margin = 30
        bar_area_w = w - 2 * margin
        bar_area_h = h - 2 * margin - 20
        bar_count = len(self._data)
        bar_width = bar_area_w / bar_count
        gap = bar_width * 0.25
        bar_w = bar_width - gap

        max_val = max(max(c for _, c in self._data), 1)

        # axes
        p.setPen(QColor(120, 120, 130))
        p.drawLine(margin, h - margin - 20, w - margin, h - margin - 20)  # x
        p.drawLine(margin, margin, margin, h - margin - 20)                # y

        font = QFont("Segoe UI", 9)
        p.setFont(font)

        for i, (iso_date, count) in enumerate(self._data):
            x = margin + i * bar_width + gap / 2
            bar_h = (count / max_val) * bar_area_h if max_val > 0 else 0
            y = h - margin - 20 - bar_h

            # bar
            p.setPen(Qt.PenStyle.NoPen)
            if count > 0:
                p.setBrush(QColor(239, 83, 80))
            else:
                p.setBrush(QColor(80, 80, 90))
            p.drawRoundedRect(QRectF(x, y, bar_w, max(bar_h, 2)), 3, 3)

            # date label (MM-DD)
            p.setPen(QColor(160, 160, 170))
            label = iso_date[5:]  # MM-DD
            p.drawText(QRectF(x - 2, h - margin - 15, bar_w + 4, 16),
                       Qt.AlignmentFlag.AlignHCenter, label)

            # count above bar
            if count > 0:
                p.setPen(QColor(220, 220, 220))
                p.drawText(QRectF(x, y - 20, bar_w, 18),
                           Qt.AlignmentFlag.AlignHCenter, str(count))

        p.end()


class StatsDialog(QDialog):
    """Dialog showing today's count and a weekly bar chart."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("统计")
        self.setFixedSize(360, 360)
        self.setWindowFlags(
            self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint
        )

        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # ── today row ──
        today_row = QHBoxLayout()
        today_label = QLabel("今日完成:")
        today_label.setFont(QFont("Segoe UI", 13))
        self._today_count = QLabel("0 个番茄")
        self._today_count.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        self._today_count.setStyleSheet("color: #EF5350;")

        all_label = QLabel("总计:")
        all_label.setFont(QFont("Segoe UI", 13))
        self._all_count = QLabel("0")
        self._all_count.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        self._all_count.setStyleSheet("color: #42A5F5;")

        today_row.addWidget(today_label)
        today_row.addWidget(self._today_count)
        today_row.addStretch()
        today_row.addWidget(all_label)
        today_row.addWidget(self._all_count)
        layout.addLayout(today_row)

        # separator
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background: #444;")
        sep.setFixedHeight(1)
        layout.addWidget(sep)

        # chart
        chart_label = QLabel("本周趋势")
        chart_label.setFont(QFont("Segoe UI", 12))
        layout.addWidget(chart_label)

        self._chart = _BarChart()
        layout.addWidget(self._chart, 1)

        # close button
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        close_btn.setObjectName("secondaryBtn")
        btn_row.addWidget(close_btn)
        layout.addLayout(btn_row)

    def refresh(self):
        self._today_count.setText(f"{stats.today_completed()} 个番茄")
        self._all_count.setText(str(stats.total_completed()))
        self._chart.set_data(stats.week_daily_counts())
