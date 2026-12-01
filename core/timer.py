from __future__ import annotations

import time
from enum import Enum

from PySide6.QtCore import QObject, QTimer, Signal


class TimerState(Enum):
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"


class TimerEngine(QObject):
    ticked = Signal(float, float)  # (remaining_seconds, total_seconds)
    state_changed = Signal(object)  # TimerState
    finished = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._state = TimerState.IDLE
        self._total_seconds = 0.0
        self._remaining_seconds = 0.0
        self._target_time = 0.0

        self._qtimer = QTimer(self)
        self._qtimer.setInterval(200)
        self._qtimer.timeout.connect(self._on_tick)

    @property
    def state(self) -> TimerState:
        return self._state

    @property
    def is_active(self) -> bool:
        return self._state in (TimerState.RUNNING, TimerState.PAUSED)

    @property
    def remaining_seconds(self) -> float:
        return self._remaining_seconds

    @property
    def total_seconds(self) -> float:
        return self._total_seconds

    def start(self, total_seconds: int) -> None:
        if total_seconds <= 0:
            return
        self._total_seconds = float(total_seconds)
        self._remaining_seconds = float(total_seconds)
        self._target_time = time.monotonic() + self._remaining_seconds
        self._set_state(TimerState.RUNNING)
        self._qtimer.start()
        self.ticked.emit(self._remaining_seconds, self._total_seconds)

    def pause(self) -> None:
        if self._state != TimerState.RUNNING:
            return
        self._qtimer.stop()
        self._remaining_seconds = max(0.0, self._target_time - time.monotonic())
        self._set_state(TimerState.PAUSED)
        self.ticked.emit(self._remaining_seconds, self._total_seconds)

    def resume(self) -> None:
        if self._state != TimerState.PAUSED:
            return
        self._target_time = time.monotonic() + self._remaining_seconds
        self._set_state(TimerState.RUNNING)
        self._qtimer.start()
        self.ticked.emit(self._remaining_seconds, self._total_seconds)

    def cancel(self) -> None:
        self._qtimer.stop()
        self._remaining_seconds = 0.0
        self._total_seconds = 0.0
        self._set_state(TimerState.IDLE)

    def _on_tick(self) -> None:
        remaining = self._target_time - time.monotonic()
        if remaining <= 0:
            self._qtimer.stop()
            self._remaining_seconds = 0.0
            self._set_state(TimerState.IDLE)
            self.finished.emit()
            return

        self._remaining_seconds = remaining
        self.ticked.emit(self._remaining_seconds, self._total_seconds)

    def _set_state(self, new_state: TimerState) -> None:
        if self._state != new_state:
            self._state = new_state
            self.state_changed.emit(new_state)

    @staticmethod
    def format_seconds(total_seconds: int) -> str:
        total_seconds = max(0, int(total_seconds))
        hours, rem = divmod(total_seconds, 3600)
        minutes, seconds = divmod(rem, 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"