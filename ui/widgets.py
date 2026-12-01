from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QAbstractSpinBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QSpinBox,
    QToolButton,
    QVBoxLayout,
    QWidget,
)


class ZeroPaddedSpinBox(QSpinBox):
    def textFromValue(self, value: int) -> str:
        return f"{value:02d}"


class TimeUnitCard(QFrame):
    value_changed = Signal(int)

    def __init__(self, title: str, maximum: int, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("unitCard")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 10)
        layout.setSpacing(6)

        lbl = QLabel(title.upper())
        lbl.setObjectName("unitTitle")
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(lbl)

        row = QHBoxLayout()
        row.setSpacing(4)

        self.btn_minus = QToolButton()
        self.btn_minus.setObjectName("stepBtn")
        self.btn_minus.setText("−")
        self.btn_minus.setFixedSize(26, 26)
        self.btn_minus.setAutoRepeat(True)
        self.btn_minus.setCursor(Qt.CursorShape.PointingHandCursor)

        self.spin = ZeroPaddedSpinBox()
        self.spin.setObjectName("unitSpin")
        self.spin.setRange(0, maximum)
        self.spin.setFrame(False)
        self.spin.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.spin.setWrapping(True)
        self.spin.setMinimumWidth(44)
        self.spin.lineEdit().setTextMargins(0, 0, 0, 0)
        self.spin.valueChanged.connect(self.value_changed.emit)

        self.btn_plus = QToolButton()
        self.btn_plus.setObjectName("stepBtn")
        self.btn_plus.setText("+")
        self.btn_plus.setFixedSize(26, 26)
        self.btn_plus.setAutoRepeat(True)
        self.btn_plus.setCursor(Qt.CursorShape.PointingHandCursor)

        self.btn_minus.clicked.connect(self.spin.stepDown)
        self.btn_plus.clicked.connect(self.spin.stepUp)

        row.addWidget(self.btn_minus)
        row.addWidget(self.spin, 1)
        row.addWidget(self.btn_plus)
        layout.addLayout(row)

    def value(self) -> int:
        return self.spin.value()

    def set_value_silent(self, val: int) -> None:
        self.spin.blockSignals(True)
        self.spin.setValue(val)
        self.spin.blockSignals(False)

    def set_controls_enabled(self, enabled: bool) -> None:
        self.spin.setEnabled(enabled)
        self.btn_minus.setEnabled(enabled)
        self.btn_plus.setEnabled(enabled)