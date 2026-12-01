from __future__ import annotations

import ctypes
import platform
from contextlib import suppress

from PySide6.QtWidgets import QMainWindow, QWidget

STYLESHEET = """
* {
    font-family: "Segoe UI Variable", "Segoe UI", "Inter", sans-serif;
}
QMainWindow, QWidget#central {
    background-color: #111114;
}

/* Segmented Action Selector */
QFrame#segmented {
    background-color: #19191e;
    border: 1px solid #26262e;
    border-radius: 10px;
}
QPushButton[segment="true"] {
    background-color: transparent;
    color: #9ca3af;
    border: none;
    border-radius: 7px;
    padding: 7px 6px;
    font-size: 12px;
    font-weight: 500;
}
QPushButton[segment="true"]:hover:!checked:enabled {
    background-color: #23232b;
    color: #e4e4e7;
}
QPushButton[segment="true"]:checked {
    background-color: #2c2c36;
    color: #ffffff;
    font-weight: 600;
}
QPushButton[segment="true"]:disabled {
    color: #52525b;
}
QPushButton[segment="true"]:checked:disabled {
    background-color: #22222a;
    color: #71717a;
}

/* Hero Countdown Card */
QFrame#heroCard {
    background-color: #19191e;
    border: 1px solid #26262e;
    border-radius: 14px;
}
QLabel#countdown {
    font-family: "Cascadia Mono", "JetBrains Mono", "Consolas", monospace;
    font-size: 40px;
    font-weight: 600;
    color: #f4f4f5;
    background: transparent;
}
QLabel#countdown[warning="true"] {
    color: #f87171;
}
QLabel#meta {
    font-size: 12px;
    color: #9ca3af;
    background: transparent;
}
QProgressBar#progress {
    background-color: #26262e;
    border: none;
    border-radius: 2px;
}
QProgressBar#progress::chunk {
    background-color: #3b82f6;
    border-radius: 2px;
}
QProgressBar#progress[warning="true"]::chunk {
    background-color: #ef4444;
}

/* Time Unit Cards */
QFrame#unitCard {
    background-color: #19191e;
    border: 1px solid #26262e;
    border-radius: 12px;
}
QLabel#unitTitle {
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 1px;
    color: #71717a;
    background: transparent;
}
QSpinBox#unitSpin {
    font-family: "Cascadia Mono", "JetBrains Mono", "Consolas", monospace;
    font-size: 18px;
    font-weight: 600;
    color: #f4f4f5;
    background: transparent;
    border: none;
    padding: 0px;
    margin: 0px;
    selection-background-color: #2563eb;
}
QSpinBox#unitSpin::up-button,
QSpinBox#unitSpin::down-button {
    subcontrol-origin: border;
    width: 0px;
    height: 0px;
    border: none;
    margin: 0px;
    padding: 0px;
}
QSpinBox#unitSpin:disabled {
    color: #52525b;
}
QToolButton#stepBtn {
    background-color: #23232b;
    color: #d4d4d8;
    border: none;
    border-radius: 7px;
    font-size: 15px;
    font-weight: 600;
}
QToolButton#stepBtn:hover:enabled {
    background-color: #32323d;
    color: #ffffff;
}
QToolButton#stepBtn:pressed:enabled {
    background-color: #3f3f4c;
}
QToolButton#stepBtn:disabled {
    background-color: #16161b;
    color: #3f3f46;
}

/* Quick Preset Pills */
QPushButton#preset {
    background-color: #19191e;
    color: #d4d4d8;
    border: 1px solid #26262e;
    border-radius: 8px;
    padding: 7px 10px;
    font-size: 12px;
    font-weight: 500;
}
QPushButton#preset:hover:enabled {
    background-color: #24242d;
    border-color: #383846;
    color: #ffffff;
}
QPushButton#preset:pressed:enabled {
    background-color: #2e2e39;
}
QPushButton#preset:disabled {
    background-color: #151519;
    border-color: #1f1f26;
    color: #4b4b55;
}
QPushButton#ghost {
    background-color: transparent;
    color: #9ca3af;
    border: 1px solid #26262e;
    border-radius: 8px;
    padding: 7px 10px;
    font-size: 12px;
    font-weight: 500;
}
QPushButton#ghost:hover:enabled {
    background-color: #22222a;
    color: #f4f4f5;
}
QPushButton#ghost:disabled {
    border-color: #1c1c22;
    color: #3f3f46;
}

/* Primary & Danger Action Buttons */
QPushButton#primary {
    background-color: #2563eb;
    color: #ffffff;
    border: none;
    border-radius: 10px;
    padding: 11px 16px;
    font-size: 13px;
    font-weight: 600;
}
QPushButton#primary:hover:enabled {
    background-color: #3b82f6;
}
QPushButton#primary:pressed:enabled {
    background-color: #1d4ed8;
}
QPushButton#primary[state="running"] {
    background-color: #27272f;
    color: #f4f4f5;
    border: 1px solid #3f3f4c;
}
QPushButton#primary[state="running"]:hover:enabled {
    background-color: #32323d;
}
QPushButton#primary:disabled {
    background-color: #1b1f2a;
    color: #4f5b73;
    border: 1px solid #232938;
}

QPushButton#danger {
    background-color: #38181c;
    color: #f87171;
    border: 1px solid #5c2229;
    border-radius: 10px;
    padding: 11px 16px;
    font-size: 13px;
    font-weight: 600;
}
QPushButton#danger:hover:enabled {
    background-color: #dc2626;
    border-color: #dc2626;
    color: #ffffff;
}
QPushButton#danger:pressed:enabled {
    background-color: #b91c1c;
    border-color: #b91c1c;
}
QPushButton#danger:disabled {
    background-color: #17171c;
    color: #484852;
    border: 1px solid #22222a;
}
"""


def apply_windows_dark_titlebar(window: QMainWindow) -> None:
    if platform.system() != "Windows":
        return
    with suppress(AttributeError, OSError, TypeError, ValueError):
        hwnd = int(window.winId())
        enabled = ctypes.c_int(1)
        for attr in (20, 19):
            res = ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, attr, ctypes.byref(enabled), ctypes.sizeof(enabled)
            )
            if res == 0:
                break


def refresh_style(widget: QWidget) -> None:
    widget.style().unpolish(widget)
    widget.style().polish(widget)
    widget.update()