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


def desktop_dir():
    if sys.platform == 'win32':
        try:
            import ctypes
            buf = ctypes.create_unicode_buffer(260)
            ctypes.windll.shell32.SHGetFolderPathW(None, 0, None, 0, buf)
            if buf.value and os.path.isdir(buf.value):
                return buf.value
        except Exception:
            pass
        for key in ('OneDrive', 'USERPROFILE'):
            root = os.environ.get(key, '')
            for name in ('Desktop', 'Desktop'):
                path = os.path.join(root, name)
                if os.path.isdir(path):
                    return path
    path = os.path.join(os.path.expanduser('~'), 'Desktop')
    return path if os.path.isdir(path) else os.path.expanduser('~')


def programs_dir():
    appdata = os.environ.get('APPDATA', '')
    path = os.path.join(appdata, 'Microsoft', 'Windows', 'Start Menu', 'Programs')
    if os.path.isdir(path):
        return path
    return None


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


def _ps_quote(value):
    return "'" + str(value).replace("'", "''") + "'"


def make_shortcut(target, link_path):
    target = os.path.abspath(target)
    link_path = os.path.abspath(link_path)
    work = os.path.dirname(target)
    os.makedirs(os.path.dirname(link_path), exist_ok=True)
    ps = (
        f"$ws = New-Object -ComObject WScript.Shell; "
        f"$s = $ws.CreateShortcut({_ps_quote(link_path)}); "
        f"$s.TargetPath = {_ps_quote(target)}; "
        f"$s.WorkingDirectory = {_ps_quote(work)}; "
        f"$s.IconLocation = {_ps_quote(target)}; "
        f"$s.Save()"
    )
    flags = 0
    if sys.platform == 'win32':
        flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0)
    try:
        subprocess.run(
            ['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', ps],
            check=False,
            creationflags=flags,
            timeout=20,
        )
    except Exception:
        pass
    if os.path.exists(link_path):
        return True
    vbs = os.path.join(os.environ.get('TEMP', '.'), 'riaziyar_shortcut.vbs')
    try:
        with open(vbs, 'w', encoding='utf-8') as f:
            f.write(f'Set s = CreateObject("WScript.Shell").CreateShortcut("{link_path}")\n')
            f.write(f's.TargetPath = "{target}"\n')
            f.write(f's.WorkingDirectory = "{work}"\n')
            f.write(f's.IconLocation = "{target}"\n')
            f.write('s.Save\n')
        subprocess.run(['wscript', '//B', vbs], check=False, creationflags=flags, timeout=20)
    except Exception:
        pass
    return os.path.exists(link_path)


def do_install():
    src = find_app_exe()
    if not src:
        messagebox.showerror('Riaziyar', 'App file not found.')
        return None
    dest_dir = install_dir()
    dest = os.path.join(dest_dir, 'Riaziyar.exe')
    shutil.copy2(src, dest)
    desk = desktop_dir()
    ok1 = make_shortcut(dest, os.path.join(desk, 'Riaziyar.lnk'))
    prog = programs_dir()
    ok2 = False
    if prog:
        ok2 = make_shortcut(dest, os.path.join(prog, 'Riaziyar.lnk'))
    return dest, ok1 or ok2


def main():
    root = tk.Tk()
    root.title('Riaziyar Setup')
    root.geometry('540x300')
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
        wraplength=480,
        justify='right',
    ).pack(anchor='e', pady=(16, 20))

    def on_install():
        result = do_install()
        if not result:
            return
        dest, has_shortcut = result
        if has_shortcut:
            msg = 'نصب تمام شد.\nمیانبر Riaziyar روی دسکتاپ ساخته شد.'
        else:
            msg = 'نصب تمام شد.\nاگر میانبر دیده نشد، از مسیر زیر اجرا کن:\n' + dest
        messagebox.showinfo('ریاضی‌یار ششم', msg)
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
