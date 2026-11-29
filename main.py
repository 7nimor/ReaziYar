import os
import socket
import sys
import threading

from werkzeug.serving import make_server

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from PySide6.QtCore import QUrl
from PySide6.QtGui import QIcon
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEngineSettings
from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineWidgets import QWebEngineView

from app.helper import ICON_PATH
from webapp import app


def free_port():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(('127.0.0.1', 0))
    port = sock.getsockname()[1]
    sock.close()
    return port


def run_server(port):
    server = make_server('127.0.0.1', port, app, threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def main():
    port = free_port()
    server = run_server(port)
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
    settings = view.settings()
    settings.setAttribute(QWebEngineSettings.ScrollAnimatorEnabled, False)
    settings.setAttribute(QWebEngineSettings.PlaybackRequiresUserGesture, True)
    profile = view.page().profile()
    profile.setHttpCacheType(QWebEngineProfile.MemoryHttpCache)
    profile.setHttpCacheMaximumSize(8 * 1024 * 1024)
    profile.setPersistentCookiesPolicy(QWebEngineProfile.NoPersistentCookies)
    view.loadFinished.connect(
        lambda ok: view.page().runJavaScript(
            "if (document && document.body) { document.body.classList.add('desktop-fast'); }"
        ) if ok else None
    )
    view.setUrl(QUrl(f'http://127.0.0.1:{port}/'))
    view.show()
    code = qt.exec()
    server.shutdown()
    sys.exit(code)


if __name__ == '__main__':
    main()
