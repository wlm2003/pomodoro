"""Session manager — orchestrates the work / break cycle."""

from enum import Enum, auto

from PyQt6.QtCore import QObject, pyqtSignal


class SessionMode(Enum):
    WORK = auto()
    SHORT_BREAK = auto()
    LONG_BREAK = auto()


DEFAULTS = {
    "work_minutes": 25,
    "short_break_minutes": 5,
    "long_break_minutes": 15,
    "long_break_interval": 4,  # every N work sessions
    "auto_start_next": False,
}


class SessionManager(QObject):
    """Tracks the current mode, work-session count, and handles transitions."""

    mode_changed = pyqtSignal(SessionMode)        # new mode
    session_count_changed = pyqtSignal(int)       # completed work count in this cycle

    def __init__(self, parent=None):
        super().__init__(parent)
        self._mode = SessionMode.WORK
        self._work_count = 0          # completed work sessions in current cycle
        self._total_work_count = 0    # all-time (for stats display)
        self._settings = dict(DEFAULTS)

    # ── public API ──────────────────────────────────────────────

    @property
    def mode(self) -> SessionMode:
        return self._mode

    @property
    def work_count(self) -> int:
        return self._work_count

    @property
    def total_work_count(self) -> int:
        return self._total_work_count

    def update_settings(self, **kwargs):
        """Update settings with any subset of DEFAULTS keys."""
        for k, v in kwargs.items():
            if k in self._settings:
                self._settings[k] = v

    def setting(self, key: str, default=None):
        return self._settings.get(key, default)

    @property
    def settings(self) -> dict:
        return dict(self._settings)

    def duration_for_mode(self, mode: SessionMode | None = None) -> int:
        """Return duration in minutes for *mode* (or current mode if None)."""
        m = mode or self._mode
        if m == SessionMode.WORK:
            return self._settings["work_minutes"]
        elif m == SessionMode.SHORT_BREAK:
            return self._settings["short_break_minutes"]
        else:
            return self._settings["long_break_minutes"]

    # ── transition ──────────────────────────────────────────────

    def advance(self):
        """Called when the current timer finishes.  Move to the next mode."""
        if self._mode == SessionMode.WORK:
            self._work_count += 1
            self._total_work_count += 1
            # decide next mode
            if self._work_count % self._settings["long_break_interval"] == 0:
                new_mode = SessionMode.LONG_BREAK
            else:
                new_mode = SessionMode.SHORT_BREAK
        else:
            # break finished → back to work
            new_mode = SessionMode.WORK

        self._mode = new_mode
        self.mode_changed.emit(new_mode)
        return new_mode

    def reset_cycle(self):
        """Reset the work-count cycle (keep total)."""
        self._work_count = 0
        self._mode = SessionMode.WORK
        self.mode_changed.emit(SessionMode.WORK)

    def skip_to_work(self):
        """Skip current break → go to work."""
        if self._mode != SessionMode.WORK:
            self._mode = SessionMode.WORK
            self.mode_changed.emit(SessionMode.WORK)

    @property
    def long_break_interval(self) -> int:
        return self._settings["long_break_interval"]

    @property
    def auto_start_next(self) -> bool:
        return self._settings["auto_start_next"]
