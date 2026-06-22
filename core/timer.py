"""Pomodoro countdown timer — QTimer-driven, 1-second precision."""

from PyQt6.QtCore import QTimer, QObject, pyqtSignal


class TimerState:
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"


class PomodoroTimer(QObject):
    """Countdown timer with tick / finished / state-changed signals."""

    tick = pyqtSignal(int)            # remaining seconds
    finished = pyqtSignal()
    state_changed = pyqtSignal(str)   # TimerState value

    def __init__(self, parent=None):
        super().__init__(parent)
        self._qtimer = QTimer(self)
        self._qtimer.setInterval(1000)  # 1 s
        self._qtimer.timeout.connect(self._on_tick)

        self._duration_s = 25 * 60     # default 25 min
        self._remaining = self._duration_s
        self._state = TimerState.IDLE

    # ── public API ──────────────────────────────────────────────

    def set_duration(self, minutes: int):
        """Set total duration in minutes (resets timer to IDLE)."""
        self._duration_s = max(1, minutes) * 60
        self.reset()

    @property
    def duration_minutes(self) -> int:
        return self._duration_s // 60

    @property
    def remaining(self) -> int:
        return self._remaining

    @property
    def state(self) -> str:
        return self._state

    @property
    def is_running(self) -> bool:
        return self._state == TimerState.RUNNING

    @property
    def progress(self) -> float:
        """Return 0.0 → 1.0 fraction completed."""
        if self._duration_s == 0:
            return 0.0
        return 1.0 - (self._remaining / self._duration_s)

    # ── actions ─────────────────────────────────────────────────

    def start(self):
        if self._state == TimerState.IDLE:
            self._remaining = self._duration_s
        if self._state in (TimerState.IDLE, TimerState.PAUSED):
            self._qtimer.start()
            self._set_state(TimerState.RUNNING)

    def pause(self):
        if self._state == TimerState.RUNNING:
            self._qtimer.stop()
            self._set_state(TimerState.PAUSED)

    def reset(self):
        self._qtimer.stop()
        self._remaining = self._duration_s
        self._set_state(TimerState.IDLE)
        self.tick.emit(self._remaining)

    def skip(self):
        """Skip to end — emits finished."""
        self._qtimer.stop()
        self._remaining = 0
        self._set_state(TimerState.IDLE)
        self.finished.emit()

    # ── internals ───────────────────────────────────────────────

    def _on_tick(self):
        self._remaining -= 1
        self.tick.emit(self._remaining)
        if self._remaining <= 0:
            self._qtimer.stop()
            self._set_state(TimerState.IDLE)
            self.finished.emit()

    def _set_state(self, state: str):
        if self._state != state:
            self._state = state
            self.state_changed.emit(state)
