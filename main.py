import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from PySide6.QtWidgets import QApplication

from app.qt_app import RiaziyarQtApp


def main():
    app = QApplication(sys.argv)
    win = RiaziyarQtApp()
    win.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
