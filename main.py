import os
import sys
import threading
import time
import webbrowser

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app.db import Database


def open_browser():
    time.sleep(1.0)
    webbrowser.open('http://127.0.0.1:5055/')


def main():
    Database.init()
    from webapp import app
    threading.Thread(target=open_browser, daemon=True).start()
    app.run(host='127.0.0.1', port=5055, debug=False, use_reloader=False)


if __name__ == '__main__':
    main()
