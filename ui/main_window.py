"""Main application window — frameless, with system tray and all widgets."""

import struct
import math
import os

from PyQt6.QtCore import Qt, QTimer, QPoint, QSize, QUrl
from PyQt6.QtGui import QAction, QIcon, QFont, QPainter, QPixmap, QColor
from PyQt6.QtMultimedia import QSoundEffect
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QMenu, QSystemTrayIcon, QApplication,
)

from core.timer import PomodoroTimer, TimerState
from core.session import SessionManager, SessionMode
from core import stats as stats_store
from ui.timer_display import TimerDisplay
from ui.control_panel import ControlPanel
from ui.settings_dialog import SettingsDialog
from ui.stats_dialog import StatsDialog

SOUND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "sounds")


class MainWindow(QMainWindow):
    """Frameless main window for the Pomodoro app."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("番茄钟")
        self.setFixedSize(380, 520)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, False)

        # Keep-on-top state
        self._always_on_top = False

        # Core
        self._timer = PomodoroTimer(self)
        self._session = SessionManager(self)

        # Wire signals
        self._timer.tick.connect(self._on_tick)
        self._timer.finished.connect(self._on_finished)
        self._timer.state_changed.connect(self._on_timer_state_changed)

        # Build UI
        self._init_ui()
        self._init_tray()
        self._init_sounds()

        # Apply initial mode
        self._apply_mode(self._session.mode)
        self._timer.set_duration(self._session.duration_for_mode())

        # Drag state
        self._drag_pos: QPoint | None = None

    # ── UI construction ─────────────────────────────────────────

    def _init_ui(self):
        central = QWidget()
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── custom title bar ──
        title_bar = QWidget()
        title_bar.setFixedHeight(36)
        title_bar.setObjectName("titleBar")
        tb_layout = QHBoxLayout(title_bar)
        tb_layout.setContentsMargins(12, 0, 4, 0)
        tb_layout.setSpacing(6)

        title_label = QLabel("🍅 番茄钟")
        title_label.setFont(QFont("Segoe UI", 11))
        title_label.setStyleSheet("color: #ccc; background: transparent;")

        # Stats button
        self._stats_btn = QPushButton("统计")
        self._stats_btn.setFixedSize(40, 24)
        self._stats_btn.setObjectName("titleBtn")
        self._stats_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._stats_btn.clicked.connect(self._show_stats)

        # Pin / always-on-top toggle
        self._pin_btn = QPushButton("📌")
        self._pin_btn.setFixedSize(28, 24)
        self._pin_btn.setObjectName("titleBtn")
        self._pin_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._pin_btn.setToolTip("窗口置顶")
        self._pin_btn.clicked.connect(self._toggle_pin)

        # Settings
        self._settings_btn = QPushButton("⚙")
        self._settings_btn.setFixedSize(28, 24)
        self._settings_btn.setObjectName("titleBtn")
        self._settings_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._settings_btn.clicked.connect(self._show_settings)

        # Minimize
        min_btn = QPushButton("─")
        min_btn.setFixedSize(28, 24)
        min_btn.setObjectName("titleBtn")
        min_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        min_btn.clicked.connect(self.showMinimized)

        # Close
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(28, 24)
        close_btn.setObjectName("closeBtn")
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.clicked.connect(self._quit)

        tb_layout.addWidget(title_label)
        tb_layout.addStretch()
        tb_layout.addWidget(self._stats_btn)
        tb_layout.addWidget(self._pin_btn)
        tb_layout.addWidget(self._settings_btn)
        tb_layout.addWidget(min_btn)
        tb_layout.addWidget(close_btn)

        root.addWidget(title_bar)

        # ── timer display ──
        self._display = TimerDisplay()
        root.addWidget(self._display, 1)

        # ── control panel ──
        self._controls = ControlPanel()
        self._controls.start_clicked.connect(self._on_start)
        self._controls.pause_clicked.connect(self._on_pause)
        self._controls.reset_clicked.connect(self._on_reset)
        root.addWidget(self._controls)

    # ── system tray ─────────────────────────────────────────────

    def _init_tray(self):
        icon = self._make_tray_icon()
        self._tray = QSystemTrayIcon(icon, self)
        self._tray.setToolTip("番茄钟")

        menu = QMenu()
        menu.addAction("显示窗口", self._show_from_tray)
        menu.addSeparator()
        menu.addAction("开始", self._on_start)
        menu.addAction("暂停", self._on_pause)
        menu.addAction("跳过", self._on_reset)
        menu.addSeparator()
        menu.addAction("退出", self._quit)

        self._tray.setContextMenu(menu)
        self._tray.activated.connect(self._on_tray_activated)
        self._tray.show()

    def _make_tray_icon(self) -> QIcon:
        pix = QPixmap(32, 32)
        pix.fill(Qt.GlobalColor.transparent)
        p = QPainter(pix)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setBrush(QColor(239, 83, 80))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(2, 2, 28, 28)
        p.setBrush(QColor(40, 40, 45))
        p.drawEllipse(12, 5, 8, 8)
        p.end()
        return QIcon(pix)

    def _on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._show_from_tray()

    def _show_from_tray(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def closeEvent(self, event):
        # Minimize to tray instead of closing
        if self._tray.isVisible():
            self.hide()
            self._tray.showMessage("番茄钟", "已最小化到系统托盘", QSystemTrayIcon.MessageIcon.Information, 1500)
            event.ignore()
        else:
            self._quit()

    # ── sounds ──────────────────────────────────────────────────

    def _init_sounds(self):
        os.makedirs(SOUND_DIR, exist_ok=True)

        self._work_end_sound = self._ensure_sound("work_end.wav", 880.0)
        self._break_end_sound = self._ensure_sound("break_end.wav", 660.0)

    def _ensure_sound(self, filename: str, freq: float) -> QSoundEffect:
        path = os.path.join(SOUND_DIR, filename)
        if not os.path.exists(path):
            _generate_beep_wav(path, freq, duration_ms=600)
        fx = QSoundEffect(self)
        fx.setSource(QUrl.fromLocalFile(path))
        fx.setVolume(0.7)
        return fx

    # ── mode application ────────────────────────────────────────

    def _apply_mode(self, mode: SessionMode):
        self._controls.set_mode(mode)
        remaining = self._timer.remaining
        progress = self._timer.progress
        wc = self._session.work_count or 1
        self._display.update_state(mode, progress, remaining, wc)

        # Update title
        labels = {SessionMode.WORK: "🍅 专注",
                  SessionMode.SHORT_BREAK: "☕ 短休息",
                  SessionMode.LONG_BREAK: "🌴 长休息"}
        self.setWindowTitle(labels.get(mode, "番茄钟"))

    # ── timer callbacks ─────────────────────────────────────────

    def _on_tick(self, remaining: int):
        self._display.update_state(
            self._session.mode, self._timer.progress, remaining,
            self._session.work_count or 1,
        )

    def _on_finished(self):
        # Record to stats
        mode = self._session.mode
        if mode == SessionMode.WORK:
            stats_store.record_session("work", self._timer.duration_minutes * 60, completed=True)
        elif mode == SessionMode.SHORT_BREAK:
            stats_store.record_session("short_break", self._timer.duration_minutes * 60, completed=True)
        elif mode == SessionMode.LONG_BREAK:
            stats_store.record_session("long_break", self._timer.duration_minutes * 60, completed=True)

        # Notify
        sound_enabled = self._session.setting("sound_enabled", True)
        if sound_enabled:
            if mode == SessionMode.WORK:
                self._work_end_sound.play()
            else:
                self._break_end_sound.play()

        msg = "休息一下吧！" if mode == SessionMode.WORK else (
            "休息结束，开始下一个番茄！" if mode == SessionMode.SHORT_BREAK else "长休结束，继续加油！"
        )
        self._tray.showMessage("番茄钟", msg, QSystemTrayIcon.MessageIcon.Information, 3000)

        # Advance session
        new_mode = self._session.advance()
        self._apply_mode(new_mode)
        self._timer.set_duration(self._session.duration_for_mode(new_mode))

        # Auto-start?
        if self._session.auto_start_next:
            self._timer.start()
            self._controls.set_running(True)

    def _on_timer_state_changed(self, state: str):
        self._controls.set_running(state == TimerState.RUNNING)

    # ── control actions ─────────────────────────────────────────

    def _on_start(self):
        self._timer.start()
        self._controls.set_running(True)

    def _on_pause(self):
        self._timer.pause()
        self._controls.set_running(False)

    def _on_reset(self):
        self._timer.reset()
        mode = self._session.mode
        self._timer.set_duration(self._session.duration_for_mode(mode))
        self._controls.set_running(False)
        self._display.update_state(mode, 0.0, self._timer.remaining,
                                   self._session.work_count or 1)

    # ── dialogs ─────────────────────────────────────────────────

    def _show_settings(self):
        dlg = SettingsDialog(self._session.settings, self)
        if dlg.exec() == SettingsDialog.DialogCode.Accepted:
            new = dlg.get_settings()
            self._session.update_settings(**new)
            # Re-apply timer duration for current mode
            self._timer.set_duration(self._session.duration_for_mode())
            self._display.update_state(
                self._session.mode, 0.0, self._timer.remaining,
                self._session.work_count or 1,
            )
            self._controls.set_running(False)

    def _show_stats(self):
        dlg = StatsDialog(self)
        dlg.refresh()
        dlg.exec()

    def _toggle_pin(self):
        self._always_on_top = not self._always_on_top
        if self._always_on_top:
            self.setWindowFlags(self.windowFlags() | Qt.WindowType.WindowStaysOnTopHint)
            self._pin_btn.setStyleSheet(
                "background: #EF5350; color: #fff; border-radius: 4px; font-size: 14px;"
            )
        else:
            self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowStaysOnTopHint)
            self._pin_btn.setStyleSheet("")
        self.show()  # re-show after flag change

    # ── window drag ─────────────────────────────────────────────

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            # Only drag from title bar area
            if event.position().y() < 40:
                self._drag_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self._drag_pos is not None:
            delta = event.globalPosition().toPoint() - self._drag_pos
            self.move(self.pos() + delta)
            self._drag_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        self._drag_pos = None

    # ── cleanup ─────────────────────────────────────────────────

    def _quit(self):
        self._tray.hide()
        QApplication.quit()


# ═══════════════════════════════════════════════════════════════
#  Sound utility
# ═══════════════════════════════════════════════════════════════

def _generate_beep_wav(path: str, freq: float, duration_ms: int = 400, sample_rate: int = 44100):
    """Generate a simple sine-wave WAV file — no external dependencies."""
    n_samples = int(sample_rate * duration_ms / 1000)
    amplitude = 0.6 * 32767  # 16-bit

    samples = []
    for i in range(n_samples):
        t = i / sample_rate
        # Sine wave with exponential decay envelope
        envelope = math.exp(-3.0 * t / (duration_ms / 1000.0))
        value = int(amplitude * envelope * math.sin(2 * math.pi * freq * t))
        samples.append(value)

    # WAV header + data
    data_size = n_samples * 2
    with open(path, "wb") as f:
        f.write(b"RIFF")
        f.write(struct.pack("<I", 36 + data_size))
        f.write(b"WAVE")
        f.write(b"fmt ")
        f.write(struct.pack("<I", 16))           # chunk size
        f.write(struct.pack("<H", 1))            # PCM
        f.write(struct.pack("<H", 1))            # mono
        f.write(struct.pack("<I", sample_rate))
        f.write(struct.pack("<I", sample_rate * 2))  # byte rate
        f.write(struct.pack("<H", 2))            # block align
        f.write(struct.pack("<H", 16))           # bits per sample
        f.write(b"data")
        f.write(struct.pack("<I", data_size))
        for s in samples:
            f.write(struct.pack("<h", s))

