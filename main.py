#!/usr/bin/env python3
"""Pomodoro Timer — a desktop productivity app built with PyQt6."""

import sys
import os

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QApplication

from ui.main_window import MainWindow

# ── Dark theme stylesheet ───────────────────────────────────────
STYLE = """
/* ── Global ── */
* {
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
}

QMainWindow, QDialog {
    background-color: #2B2B2E;
    color: #E0E0E0;
}

#centralWidget {
    background-color: #2B2B2E;
}

/* ── Title bar ── */
#titleBar {
    background-color: #1E1E22;
    border-bottom: 1px solid #3A3A3E;
}

#titleBtn, #closeBtn {
    background: transparent;
    color: #AAA;
    border: none;
    font-size: 13px;
}

#titleBtn:hover {
    background: #3A3A3E;
    border-radius: 4px;
}

#closeBtn:hover {
    background: #D32F2F;
    color: white;
    border-radius: 4px;
}

/* ── Main button ── */
#mainBtn {
    background-color: #EF5350;
    color: white;
    border: none;
    border-radius: 24px;
    font-weight: bold;
}

#mainBtn:hover {
    background-color: #E53935;
}

#mainBtn:pressed {
    background-color: #C62828;
}

/* ── Reset button ── */
#resetBtn {
    background-color: #3A3A3E;
    color: #CCC;
    border: none;
    border-radius: 18px;
}

#resetBtn:hover {
    background-color: #4A4A4E;
}

/* ── Secondary / primary buttons in dialogs ── */
#secondaryBtn {
    background-color: #3A3A3E;
    color: #CCC;
    border: none;
    border-radius: 6px;
    padding: 6px 18px;
    font-size: 13px;
}

#secondaryBtn:hover {
    background-color: #4A4A4E;
}

#primaryBtn {
    background-color: #EF5350;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 6px 18px;
    font-size: 13px;
    font-weight: bold;
}

#primaryBtn:hover {
    background-color: #E53935;
}

/* ── Dialog / Group ── */
QDialog {
    background-color: #2B2B2E;
}

QGroupBox {
    font-size: 13px;
    color: #BBB;
    border: 1px solid #3A3A3E;
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 16px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: #CCC;
}

/* ── Spin boxes ── */
QSpinBox {
    background-color: #3A3A3E;
    color: #E0E0E0;
    border: 1px solid #555;
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 13px;
}

QSpinBox:hover {
    border-color: #EF5350;
}

/* ── Check boxes ── */
QCheckBox {
    color: #CCC;
    spacing: 8px;
    font-size: 13px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 3px;
    border: 2px solid #666;
    background: #3A3A3E;
}

QCheckBox::indicator:checked {
    background: #EF5350;
    border-color: #EF5350;
}

/* ── Menu ── */
QMenu {
    background-color: #2B2B2E;
    border: 1px solid #444;
    padding: 4px;
    color: #DDD;
}

QMenu::item {
    padding: 6px 24px;
    border-radius: 4px;
}

QMenu::item:selected {
    background-color: #EF5350;
    color: white;
}

QMenu::separator {
    height: 1px;
    background: #444;
    margin: 4px 8px;
}
"""


def main():
    # High-DPI support
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QApplication(sys.argv)
    app.setApplicationName("番茄钟")
    app.setOrganizationName("Pomodoro")
    app.setApplicationDisplayName("番茄钟")

    # Load style
    app.setStyleSheet(STYLE)

    # Default font
    font = QFont("Segoe UI", 11)
    app.setFont(font)

    # Create & center window
    window = MainWindow()
    screen = app.primaryScreen()
    if screen:
        geo = screen.availableGeometry()
        x = (geo.width() - window.width()) // 2 + geo.x()
        y = (geo.height() - window.height()) // 2 + geo.y()
        window.move(x, y)

    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
