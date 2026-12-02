from __future__ import annotations

from PySide6.QtCore import QObject, Signal
from PySide6.QtNetwork import QLocalServer, QLocalSocket


class SingleInstance(QObject):
    activate_requested = Signal()

    def __init__(self, key: str, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._key = key
        self._server: QLocalServer | None = None

    def try_lock_or_notify(self) -> bool:
        """Return True if primary instance, False if another is active."""
        socket = QLocalSocket(self)
        socket.connectToServer(self._key)
        if socket.waitForConnected(200):
            socket.write(b"SHOW")
            socket.flush()
            socket.waitForBytesWritten(200)
            socket.disconnectFromServer()
            return False

        QLocalServer.removeServer(self._key)
        self._server = QLocalServer(self)
        self._server.setSocketOptions(
            QLocalServer.SocketOption.UserAccessOption
        )
        self._server.newConnection.connect(self._on_new_connection)
        return self._server.listen(self._key)

    def close(self) -> None:
        if self._server is not None:
            self._server.close()
            QLocalServer.removeServer(self._key)
            self._server = None

    def _on_new_connection(self) -> None:
        if self._server is None:
            return
        while self._server.hasPendingConnections():
            conn = self._server.nextPendingConnection()
            if conn is not None:
                conn.waitForReadyRead(100)
                conn.readAll()
                conn.disconnectFromServer()
                conn.deleteLater()
        self.activate_requested.emit()