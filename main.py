import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication

from core.single_instance import SingleInstance
from ui.main_window import ShutdownTimerWindow

INSTANCE_KEY = "ShutdownTimerSingleInstance"

def main() -> None:
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setQuitOnLastWindowClosed(False)
    instance = SingleInstance(INSTANCE_KEY, app)
    if not instance.try_lock_or_notify():
        sys.exit(0)
    app.aboutToQuit.connect(instance.close)
    font = app.font()
    font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
    app.setFont(font)

    window = ShutdownTimerWindow()
    instance.activate_requested.connect(window.restore_window)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()