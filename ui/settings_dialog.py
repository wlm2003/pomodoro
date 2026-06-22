"""Settings dialog for customising durations and behaviour."""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QSpinBox,
    QCheckBox, QPushButton, QGroupBox, QFormLayout,
)

DEFAULTS = {
    "work_minutes": 25,
    "short_break_minutes": 5,
    "long_break_minutes": 15,
    "long_break_interval": 4,
    "auto_start_next": False,
    "sound_enabled": True,
}


class SettingsDialog(QDialog):
    """Modal dialog to tweak timer settings."""

    def __init__(self, current_settings: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle("设置")
        self.setFixedSize(340, 380)
        self.setWindowFlags(
            self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint
        )
        self._current = dict(current_settings)

        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        # ── durations group ──
        dur_group = QGroupBox("时长设置（分钟）")
        dur_form = QFormLayout(dur_group)

        self._work_spin = QSpinBox()
        self._work_spin.setRange(1, 120)
        self._work_spin.setValue(self._current.get("work_minutes", 25))
        dur_form.addRow("工作时间:", self._work_spin)

        self._short_break_spin = QSpinBox()
        self._short_break_spin.setRange(1, 60)
        self._short_break_spin.setValue(self._current.get("short_break_minutes", 5))
        dur_form.addRow("短休息:", self._short_break_spin)

        self._long_break_spin = QSpinBox()
        self._long_break_spin.setRange(1, 60)
        self._long_break_spin.setValue(self._current.get("long_break_minutes", 15))
        dur_form.addRow("长休息:", self._long_break_spin)

        self._interval_spin = QSpinBox()
        self._interval_spin.setRange(1, 10)
        self._interval_spin.setValue(self._current.get("long_break_interval", 4))
        self._interval_spin.setToolTip("每完成 N 个番茄后进入长休息")
        dur_form.addRow("长休间隔:", self._interval_spin)

        layout.addWidget(dur_group)

        # ── behaviour group ──
        beh_group = QGroupBox("行为")
        beh_layout = QVBoxLayout(beh_group)

        self._auto_check = QCheckBox("计时结束后自动开始下一阶段")
        self._auto_check.setChecked(self._current.get("auto_start_next", False))
        beh_layout.addWidget(self._auto_check)

        self._sound_check = QCheckBox("播放提示音")
        self._sound_check.setChecked(self._current.get("sound_enabled", True))
        beh_layout.addWidget(self._sound_check)

        layout.addWidget(beh_group)

        # ── buttons ──
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        cancel_btn.setObjectName("secondaryBtn")

        save_btn = QPushButton("保存")
        save_btn.clicked.connect(self.accept)
        save_btn.setObjectName("primaryBtn")

        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(save_btn)
        layout.addLayout(btn_layout)

    def get_settings(self) -> dict:
        return {
            "work_minutes": self._work_spin.value(),
            "short_break_minutes": self._short_break_spin.value(),
            "long_break_minutes": self._long_break_spin.value(),
            "long_break_interval": self._interval_spin.value(),
            "auto_start_next": self._auto_check.isChecked(),
            "sound_enabled": self._sound_check.isChecked(),
        }
