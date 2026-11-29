import os
import sys
import threading
import time
import webbrowser

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app.db import Database
from app.helper import ICON_PATH, LOGO_PATH, WRITE_DIR


def open_browser():
    time.sleep(1.0)
    webbrowser.open('http://127.0.0.1:5055/')


def _exec_command():
    if getattr(sys, 'frozen', False):
        return sys.executable
    return f'{sys.executable} "{os.path.join(ROOT, "main.py")}"'


def ensure_linux_shortcut():
    if sys.platform != 'linux':
        return
    flag = os.path.join(WRITE_DIR, '.riaziyar_linux_shortcut')
    if os.path.exists(flag):
        return
    exec_cmd = _exec_command()
    icon = LOGO_PATH if os.path.exists(LOGO_PATH) else (ICON_PATH if os.path.exists(ICON_PATH) else '')
    content = (
        '[Desktop Entry]\n'
        'Version=1.0\n'
        'Type=Application\n'
        'Name=ریاضی‌یار ششم\n'
        'Name[en]=Riaziyar\n'
        'Comment=ریاضی پایه ششم\n'
        f'Exec={exec_cmd}\n'
        f'Icon={icon}\n'
        'Terminal=false\n'
        'Categories=Education;\n'
        'StartupNotify=true\n'
    )
    homes = [
        os.path.join(os.path.expanduser('~'), 'Desktop'),
        os.path.join(os.path.expanduser('~'), 'دسکتاپ'),
        os.path.join(os.path.expanduser('~'), '.local', 'share', 'applications'),
    ]
    for folder in homes:
        try:
            os.makedirs(folder, exist_ok=True)
            path = os.path.join(folder, 'riaziyar.desktop')
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            os.chmod(path, 0o755)
        except Exception:
            pass
    try:
        with open(flag, 'w', encoding='utf-8') as f:
            f.write('1')
    except Exception:
        pass


def main():
    Database.init()
    ensure_linux_shortcut()
    from webapp import app
    threading.Thread(target=open_browser, daemon=True).start()
    app.run(host='127.0.0.1', port=5055, debug=False, use_reloader=False)


if __name__ == '__main__':
    main()
