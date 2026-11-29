import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app.db import Database
from app.ui.app import RiaziyarApp


def main():
    Database.init()
    app = RiaziyarApp()
    app.mainloop()


if __name__ == '__main__':
    main()
