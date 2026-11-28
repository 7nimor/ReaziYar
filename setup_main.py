import os
import shutil
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox

CREDIT = (
    'این محصول حاصل تلاش معلم کلاس ششم مدرسه شهید نیک‌نژاد '
    'ناحیه ۴ کرج، نیما اورنگی تهیه شده است.'
)


def bundle_dir():
    if getattr(sys, 'frozen', False):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))


def install_dir():
    base = os.environ.get('LOCALAPPDATA') or os.path.expanduser('~')
    path = os.path.join(base, 'Riaziyar')
    os.makedirs(path, exist_ok=True)
    return path


def find_app_exe():
    candidates = [
        os.path.join(bundle_dir(), 'Riaziyar.exe'),
        os.path.join(os.path.dirname(sys.executable), 'Riaziyar.exe'),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dist', 'Riaziyar.exe'),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def make_shortcut(target, link_path):
    ps = (
        f"$ws = New-Object -ComObject WScript.Shell; "
        f"$s = $ws.CreateShortcut('{link_path}'); "
        f"$s.TargetPath = '{target}'; "
        f"$s.WorkingDirectory = '{os.path.dirname(target)}'; "
        f"$s.IconLocation = '{target}'; "
        f"$s.Save()"
    )
    subprocess.run(
        ['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', ps],
        check=False,
        creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
    )


def do_install():
    src = find_app_exe()
    if not src:
        messagebox.showerror('ریاضی‌یار', 'فایل برنامه پیدا نشد.')
        return None
    dest_dir = install_dir()
    dest = os.path.join(dest_dir, 'Riaziyar.exe')
    shutil.copy2(src, dest)
    desktop = os.path.join(os.path.expanduser('~'), 'Desktop')
    if not os.path.isdir(desktop):
        desktop = os.path.join(os.environ.get('USERPROFILE', ''), 'Desktop')
    make_shortcut(dest, os.path.join(desktop, 'ریاضی‌یار ششم.lnk'))
    programs = os.path.join(
        os.environ.get('APPDATA', ''),
        'Microsoft', 'Windows', 'Start Menu', 'Programs',
    )
    if os.path.isdir(programs):
        make_shortcut(dest, os.path.join(programs, 'ریاضی‌یار ششم.lnk'))
    return dest


def main():
    root = tk.Tk()
    root.title('نصب ریاضی‌یار ششم')
    root.geometry('520x280')
    root.resizable(False, False)
    try:
        root.iconbitmap(default=os.path.join(bundle_dir(), 'app.ico'))
    except Exception:
        pass
    frame = tk.Frame(root, padx=24, pady=20)
    frame.pack(fill='both', expand=True)
    tk.Label(frame, text='ریاضی‌یار ششم', font=('Tahoma', 18, 'bold')).pack(anchor='e')
    tk.Label(
        frame,
        text=CREDIT,
        font=('Tahoma', 11),
        wraplength=460,
        justify='right',
    ).pack(anchor='e', pady=(16, 20))

    def on_install():
        dest = do_install()
        if not dest:
            return
        messagebox.showinfo('ریاضی‌یار ششم', 'نصب تمام شد.\nمیانبر روی دسکتاپ ساخته شد.')
        root.destroy()
        os.startfile(dest)

    btn = tk.Button(
        frame,
        text='نصب برنامه',
        font=('Tahoma', 13, 'bold'),
        width=18,
        height=2,
        command=on_install,
    )
    btn.pack(pady=8)
    tk.Label(
        frame,
        text='نیازی به نصب پایتون یا پیش‌نیاز دیگری نیست.',
        font=('Tahoma', 9),
        fg='#555555',
    ).pack(pady=(8, 0))
    root.mainloop()


if __name__ == '__main__':
    main()
