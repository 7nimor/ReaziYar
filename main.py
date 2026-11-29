import os
import socket
import sys
import threading

from werkzeug.serving import make_server

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from PySide6.QtCore import QUrl
from PySide6.QtCore import QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineWidgets import QWebEngineView

from app.helper import ICON_PATH


def free_port():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(('127.0.0.1', 0))
    port = sock.getsockname()[1]
    sock.close()
    return port


def start_server(port):
    holder = {'server': None}

    def boot():
        from webapp import app
        server = make_server('127.0.0.1', port, app, threaded=True)
        holder['server'] = server
        server.serve_forever()

    thread = threading.Thread(target=boot, daemon=True)
    thread.start()
    return holder


def is_port_ready(port):
    try:
        with socket.create_connection(('127.0.0.1', port), timeout=0.12):
            return True
    except Exception:
        return False


def main():
    port = free_port()
    server_holder = start_server(port)
    qt = QApplication(sys.argv)
    qt.setApplicationName('Riaziyar')
    if os.path.exists(ICON_PATH):
        qt.setWindowIcon(QIcon(ICON_PATH))
    view = QWebEngineView()
    view.setWindowTitle('ریاضی‌یار ششم')
    view.resize(1180, 760)
    view.setMinimumSize(1000, 680)
    if os.path.exists(ICON_PATH):
        view.setWindowIcon(QIcon(ICON_PATH))

    def load_when_ready():
        if is_port_ready(port):
            view.setUrl(QUrl(f'http://127.0.0.1:{port}/'))
            return
        QTimer.singleShot(70, load_when_ready)

    QTimer.singleShot(10, load_when_ready)
    view.show()
    code = qt.exec()
    server = server_holder.get('server')
    if server:
        server.shutdown()
    sys.exit(code)


if __name__ == '__main__':
    main()
