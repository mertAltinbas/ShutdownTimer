from __future__ import annotations

import math
import sys
from datetime import datetime, timedelta
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import (
    QAction,
    QCloseEvent,
    QIcon,
    QKeySequence,
    QShortcut,
    QShowEvent,
)
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMenu,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QStyle,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

from core.power import ACTIONS, execute_action
from core.timer import TimerEngine, TimerState
from ui.theme import STYLESHEET, apply_windows_dark_titlebar, refresh_style
from ui.widgets import TimeUnitCard

APP_TITLE = "Shutdown Timer"

def _asset_path(relative: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1]))
    return base / relative


ICON_PATH = _asset_path("assets/timer.png")


class ShutdownTimerWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(APP_TITLE)
        self._app_icon = self._load_app_icon()
        self.setWindowIcon(self._app_icon)
        self.setMinimumSize(460, 410)
        self.resize(470, 420)
        self.setStyleSheet(STYLESHEET)

        self._dark_titlebar_applied = False
        self._quitting = False
        self._tray_notified = False
        self._tray: QSystemTrayIcon | None = None

        self._engine = TimerEngine(self)
        self._engine.ticked.connect(self._on_ticked)
        self._engine.state_changed.connect(self._on_state_changed)
        self._engine.finished.connect(self._on_finished)

        self._build_ui()
        self._setup_tray()
        self._bind_shortcuts()
        self._sync_idle_preview()

    def _load_app_icon(self) -> QIcon:
        if ICON_PATH.exists():
            return QIcon(str(ICON_PATH))
        return self.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon)

    def showEvent(self, event: QShowEvent) -> None:
        super().showEvent(event)
        if not self._dark_titlebar_applied:
            apply_windows_dark_titlebar(self)
            self._dark_titlebar_applied = True

    def _build_ui(self) -> None:
        central = QWidget(self)
        central.setObjectName("central")
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(20, 18, 20, 20)
        root.setSpacing(14)

        root.addWidget(self._build_action_selector())
        root.addWidget(self._build_hero_card())
        root.addLayout(self._build_time_cards())
        root.addLayout(self._build_presets())
        root.addStretch(1)
        root.addLayout(self._build_controls())

    def _setup_tray(self) -> None:
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return

        self._tray = QSystemTrayIcon(self._app_icon, self)
        self._tray.setToolTip(APP_TITLE)

        self._tray_menu = QMenu(self)
        self._tray_menu.aboutToShow.connect(self._sync_tray_menu)

        self._act_status = QAction(APP_TITLE, self)
        self._act_status.setEnabled(False)

        self._act_toggle = QAction("Show", self)
        self._act_toggle.triggered.connect(self._toggle_visibility)

        self._act_cancel = QAction("Cancel Timer", self)
        self._act_cancel.setEnabled(False)
        self._act_cancel.triggered.connect(self._engine.cancel)

        self._act_quit = QAction("Quit", self)
        self._act_quit.triggered.connect(self._quit_app)

        self._tray_menu.addAction(self._act_status)
        self._tray_menu.addSeparator()
        self._tray_menu.addAction(self._act_toggle)
        self._tray_menu.addAction(self._act_cancel)
        self._tray_menu.addSeparator()
        self._tray_menu.addAction(self._act_quit)

        self._tray.setContextMenu(self._tray_menu)
        self._tray.activated.connect(self._on_tray_activated)
        self._tray.show()

    def _build_action_selector(self) -> QFrame:
        seg_frame = QFrame()
        seg_frame.setObjectName("segmented")
        seg_layout = QHBoxLayout(seg_frame)
        seg_layout.setContentsMargins(4, 4, 4, 4)
        seg_layout.setSpacing(4)

        self._action_group = QButtonGroup(self)
        self._action_group.setExclusive(True)

        for idx, action in enumerate(ACTIONS):
            btn = QPushButton(action)
            btn.setProperty("segment", True)
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            if idx == 0:
                btn.setChecked(True)
            self._action_group.addButton(btn, idx)
            seg_layout.addWidget(btn)

        self._action_group.buttonClicked.connect(self._sync_idle_preview)
        return seg_frame

    def _build_hero_card(self) -> QFrame:
        hero = QFrame()
        hero.setObjectName("heroCard")
        hero_layout = QVBoxLayout(hero)
        hero_layout.setContentsMargins(18, 20, 18, 16)
        hero_layout.setSpacing(8)

        self.lbl_countdown = QLabel("00:00:00")
        self.lbl_countdown.setObjectName("countdown")
        self.lbl_countdown.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hero_layout.addWidget(self.lbl_countdown)

        self.lbl_meta = QLabel("")
        self.lbl_meta.setObjectName("meta")
        self.lbl_meta.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_meta.setFixedHeight(18)
        hero_layout.addWidget(self.lbl_meta)

        self.progress = QProgressBar()
        self.progress.setObjectName("progress")
        self.progress.setRange(0, 1000)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(4)
        hero_layout.addWidget(self.progress)

        return hero

    def _build_time_cards(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(10)

        self.card_hour = TimeUnitCard("Hours", 99)
        self.card_minute = TimeUnitCard("Minutes", 59)
        self.card_second = TimeUnitCard("Seconds", 59)

        for card in (self.card_hour, self.card_minute, self.card_second):
            card.value_changed.connect(self._sync_idle_preview)
            row.addWidget(card)

        return row

    def _build_presets(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(8)
        self._preset_buttons: list[QPushButton] = []

        for label, minutes in (("+5m", 5), ("+15m", 15), ("+30m", 30), ("+1h", 60)):
            btn = QPushButton(label)
            btn.setObjectName("preset")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _checked=False, m=minutes: self._add_minutes(m))
            row.addWidget(btn, 1)
            self._preset_buttons.append(btn)

        btn_reset = QPushButton("Reset")
        btn_reset.setObjectName("ghost")
        btn_reset.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_reset.clicked.connect(self._reset_inputs)
        row.addWidget(btn_reset, 1)
        self._preset_buttons.append(btn_reset)

        return row

    def _build_controls(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(10)

        self.btn_start = QPushButton("Start")
        self.btn_start.setObjectName("primary")
        self.btn_start.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_start.clicked.connect(self._on_start_pause_clicked)

        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.setObjectName("danger")
        self.btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_cancel.setEnabled(False)
        self.btn_cancel.clicked.connect(self._engine.cancel)

        row.addWidget(self.btn_start, 2)
        row.addWidget(self.btn_cancel, 1)
        return row

    def _bind_shortcuts(self) -> None:
        esc = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        esc.activated.connect(self._cancel_if_active)

        ctrl_enter = QShortcut(QKeySequence("Ctrl+Return"), self)
        ctrl_enter.activated.connect(self._on_start_pause_clicked)

    def _restore_window(self) -> None:
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _toggle_visibility(self) -> None:
        if self.isVisible() and not self.isMinimized():
            self.hide()
        else:
            self._restore_window()

    def _sync_tray_menu(self) -> None:
        if self._tray is None:
            return
        self._act_toggle.setText("Hide" if self.isVisible() else "Show")
        self._act_cancel.setEnabled(self._engine.is_active)

    def _set_tray_status(self, text: str) -> None:
        if self._tray is None:
            return
        self._tray.setToolTip(text)
        self._act_status.setText(text)

    def _on_tray_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason in (
            QSystemTrayIcon.ActivationReason.Trigger,
            QSystemTrayIcon.ActivationReason.DoubleClick,
        ):
            self._restore_window()

    def _quit_app(self) -> None:
        self._quitting = True
        self.close()

    def _current_action(self) -> str:
        checked = self._action_group.checkedButton()
        return checked.text() if checked else ACTIONS[0]

    def _input_total_seconds(self) -> int:
        return (
            self.card_hour.value() * 3600
            + self.card_minute.value() * 60
            + self.card_second.value()
        )

    def _set_inputs_from_seconds(self, total: int) -> None:
        total = min(max(0, total), 99 * 3600 + 59 * 60 + 59)
        hours, rem = divmod(total, 3600)
        minutes, seconds = divmod(rem, 60)
        self.card_hour.set_value_silent(hours)
        self.card_minute.set_value_silent(minutes)
        self.card_second.set_value_silent(seconds)
        self._sync_idle_preview()

    def _add_minutes(self, minutes: int) -> None:
        self._set_inputs_from_seconds(self._input_total_seconds() + minutes * 60)

    def _reset_inputs(self) -> None:
        self._set_inputs_from_seconds(0)

    def _set_warning_style(self, is_warning: bool) -> None:
        if self.lbl_countdown.property("warning") != is_warning:
            self.lbl_countdown.setProperty("warning", is_warning)
            self.progress.setProperty("warning", is_warning)
            refresh_style(self.lbl_countdown)
            refresh_style(self.progress)

    def _sync_idle_preview(self) -> None:
        if self._engine.is_active:
            return
        total = self._input_total_seconds()
        self.lbl_countdown.setText(TimerEngine.format_seconds(total))
        self.progress.setValue(0)
        self._set_warning_style(False)
        self.btn_start.setEnabled(total > 0)

        if total > 0:
            eta = (datetime.now() + timedelta(seconds=total)).strftime("%H:%M")
            self.lbl_meta.setText(f"{self._current_action()} at {eta}")
        else:
            self.lbl_meta.setText("")

    def _on_start_pause_clicked(self) -> None:
        state = self._engine.state
        if state == TimerState.IDLE:
            self._engine.start(self._input_total_seconds())
        elif state == TimerState.RUNNING:
            self._engine.pause()
        elif state == TimerState.PAUSED:
            self._engine.resume()

    def _cancel_if_active(self) -> None:
        if self._engine.is_active:
            self._engine.cancel()

    def _on_ticked(self, remaining: float, total: float) -> None:
        action = self._current_action()
        display = TimerEngine.format_seconds(math.ceil(remaining))
        self.lbl_countdown.setText(display)

        ratio = remaining / total if total > 0 else 0.0
        self.progress.setValue(int(max(0.0, min(1.0, ratio)) * 1000))
        self._set_warning_style(self._engine.state == TimerState.RUNNING and remaining <= 10.0)

        if self._engine.state == TimerState.RUNNING:
            eta = (datetime.now() + timedelta(seconds=remaining)).strftime("%H:%M")
            status = f"{display} · {action}"
            self.setWindowTitle(status)
            self.lbl_meta.setText(f"{action} at {eta}")
            self._set_tray_status(status)
        elif self._engine.state == TimerState.PAUSED:
            status = f"Paused ({display}) · {action}"
            self.setWindowTitle(status)
            self.lbl_meta.setText(f"Paused · {action}")
            self._set_tray_status(status)

    def _on_state_changed(self, state: TimerState) -> None:
        active = state != TimerState.IDLE
        for btn in self._action_group.buttons():
            btn.setEnabled(not active)
        for card in (self.card_hour, self.card_minute, self.card_second):
            card.set_controls_enabled(not active)
        for btn in self._preset_buttons:
            btn.setEnabled(not active)

        self.btn_cancel.setEnabled(active)

        if state == TimerState.RUNNING:
            self.btn_start.setText("Pause")
            self.btn_start.setProperty("state", "running")
            self.btn_start.setEnabled(True)
        elif state == TimerState.PAUSED:
            self.btn_start.setText("Resume")
            self.btn_start.setProperty("state", "idle")
            self.btn_start.setEnabled(True)
        else:
            self.btn_start.setText("Start")
            self.btn_start.setProperty("state", "idle")
            self.setWindowTitle(APP_TITLE)
            self._set_tray_status(APP_TITLE)
            self._sync_idle_preview()

        refresh_style(self.btn_start)

    def _on_finished(self) -> None:
        action = self._current_action()
        self.lbl_countdown.setText("00:00:00")
        self.progress.setValue(0)
        self.lbl_meta.setText(f"Executing {action}...")

        ok, error_msg = execute_action(action)
        if not ok:
            self._restore_window()
            self.lbl_meta.setText(f"{action} failed")
            QMessageBox.critical(
                self,
                "Action Failed",
                f"Could not execute {action}.\n\n{error_msg}",
            )

    def closeEvent(self, event: QCloseEvent) -> None:
        if not self._quitting and self._tray is not None and self._tray.isVisible():
            event.ignore()
            self.hide()
            if not self._tray_notified:
                self._tray.showMessage(
                    APP_TITLE,
                    "Still running in the system tray. Right-click the icon to quit.",
                    QSystemTrayIcon.MessageIcon.Information,
                    2500,
                )
                self._tray_notified = True
            return

        if self._engine.is_active:
            if not self.isVisible():
                self._restore_window()
            reply = QMessageBox.question(
                self,
                "Timer Active",
                "A timer is currently active. Quitting will cancel it. Exit anyway?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reply != QMessageBox.StandardButton.Yes:
                self._quitting = False
                event.ignore()
                return
            self._engine.cancel()

        if self._tray is not None:
            self._tray.hide()
        event.accept()
        QApplication.quit()