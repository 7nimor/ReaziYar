import os
import socket
import sys
import threading

from werkzeug.serving import make_server

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from PySide6.QtCore import Qt
from PySide6.QtCore import QUrl
from PySide6.QtCore import QTimer
from PySide6.QtGui import QIcon
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication
from PySide6.QtWidgets import QLabel
from PySide6.QtWidgets import QProgressBar
from PySide6.QtWidgets import QVBoxLayout
from PySide6.QtWidgets import QWidget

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


def loading_window():
    box = QWidget()
    box.setWindowTitle('ریاضی‌یار ششم')
    box.setFixedSize(520, 260)
    lay = QVBoxLayout(box)
    lay.setContentsMargins(32, 28, 32, 28)
    lay.setSpacing(16)
    t1 = QLabel('ریاضی‌یار')
    t1.setAlignment(Qt.AlignCenter)
    t1.setFont(QFont('Vazirmatn', 28, QFont.Bold))
    t2 = QLabel('در حال آماده‌سازی برنامه...')
    t2.setAlignment(Qt.AlignCenter)
    t2.setFont(QFont('Vazirmatn', 14))
    bar = QProgressBar()
    bar.setRange(0, 0)
    bar.setTextVisible(False)
    lay.addStretch(1)
    lay.addWidget(t1)
    lay.addWidget(t2)
    lay.addWidget(bar)
    lay.addStretch(1)
    box.setStyleSheet(
        "QWidget{background:#E8F6F8;color:#1D3557;}"
        "QProgressBar{border:1px solid #cfe6e8;border-radius:8px;background:#ffffff;height:14px;}"
        "QProgressBar::chunk{border-radius:8px;background:#0E8A8A;}"
    )
    if os.path.exists(ICON_PATH):
        box.setWindowIcon(QIcon(ICON_PATH))
    return box


def main():
    qt = QApplication(sys.argv)
    qt.setApplicationName('Riaziyar')
    if os.path.exists(ICON_PATH):
        qt.setWindowIcon(QIcon(ICON_PATH))
    splash = loading_window()
    splash.show()
    splash.raise_()
    splash.activateWindow()
    qt.processEvents()
    port = free_port()
    server_holder = start_server(port)
    view_holder = {'view': None, 'connected': False}

    def build_view():
        if view_holder['view'] is None:
            from PySide6.QtWebEngineWidgets import QWebEngineView
            view = QWebEngineView()
            view.setWindowTitle('ریاضی‌یار ششم')
            view.resize(1180, 760)
            view.setMinimumSize(1000, 680)
            if os.path.exists(ICON_PATH):
                view.setWindowIcon(QIcon(ICON_PATH))
            view_holder['view'] = view
        return view_holder['view']

    def on_loaded(ok):
        view = build_view()
        if ok:
            view.show()
            splash.close()
        else:
            QTimer.singleShot(120, load_when_ready)

    def load_when_ready():
        if is_port_ready(port):
            view = build_view()
            if not view_holder['connected']:
                view.loadFinished.connect(on_loaded)
                view_holder['connected'] = True
            view.setUrl(QUrl(f'http://127.0.0.1:{port}/'))
            return
        QTimer.singleShot(70, load_when_ready)

    QTimer.singleShot(0, build_view)
    QTimer.singleShot(10, load_when_ready)
    code = qt.exec()
    server = server_holder.get('server')
    if server:
        server.shutdown()
    sys.exit(code)


if __name__ == '__main__':
    main()
