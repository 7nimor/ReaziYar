import os
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import messagebox, ttk

CREDIT = (
    'این محصول حاصل تلاش معلم کلاس ششم مدرسه شهید نیک‌نژاد '
    'ناحیه ۴ کرج، نیما اورنگی تهیه شده است.'
)
APP_TITLE = 'ریاضی‌یار ششم'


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
        for root_key in ('OneDrive', 'USERPROFILE'):
            root = os.environ.get(root_key, '')
            path = os.path.join(root, 'Desktop')
            if os.path.isdir(path):
                return path
    path = os.path.join(os.path.expanduser('~'), 'Desktop')
    return path if os.path.isdir(path) else os.path.expanduser('~')


def programs_dir():
    appdata = os.environ.get('APPDATA', '')
    path = os.path.join(appdata, 'Microsoft', 'Windows', 'Start Menu', 'Programs')
    return path if os.path.isdir(path) else None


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
    flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0) if sys.platform == 'win32' else 0
    try:
        subprocess.run(
            ['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', ps],
            check=False,
            creationflags=flags,
            timeout=20,
        )
    except Exception:
        pass
    return os.path.exists(link_path)


class SetupWizard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f'Setup - {APP_TITLE}')
        self.geometry('640x420')
        self.resizable(False, False)
        self.configure(bg='#f3f3f3')
        try:
            self.iconbitmap(default=os.path.join(bundle_dir(), 'app.ico'))
        except Exception:
            pass
        self.page = 0
        self.dest_path = install_dir()
        self.make_desktop = tk.BooleanVar(value=True)
        self.launch_after = tk.BooleanVar(value=True)
        self.status_text = tk.StringVar(value='')
        self.progress = None
        self._build()
        self.show_page(0)

    def _build(self):
        self.header = tk.Frame(self, bg='#0E8A8A', height=72)
        self.header.pack(fill='x')
        self.header.pack_propagate(False)
        self.header_title = tk.Label(
            self.header, text=APP_TITLE, font=('Tahoma', 16, 'bold'),
            bg='#0E8A8A', fg='white',
        )
        self.header_title.pack(side='right', padx=20, pady=18)

        self.body = tk.Frame(self, bg='#ffffff')
        self.body.pack(fill='both', expand=True, padx=0, pady=0)

        self.footer = tk.Frame(self, bg='#f3f3f3', height=64)
        self.footer.pack(fill='x', side='bottom')
        self.footer.pack_propagate(False)
        self.btn_back = tk.Button(self.footer, text='قبلی', font=('Tahoma', 11), width=10, command=self.back)
        self.btn_next = tk.Button(self.footer, text='بعدی', font=('Tahoma', 11, 'bold'), width=12, command=self.next)
        self.btn_cancel = tk.Button(self.footer, text='انصراف', font=('Tahoma', 11), width=10, command=self.destroy)
        self.btn_cancel.pack(side='left', padx=16, pady=16)
        self.btn_next.pack(side='right', padx=16, pady=16)
        self.btn_back.pack(side='right', pady=16)

        self.pages = []
        self.pages.append(self._page_welcome())
        self.pages.append(self._page_options())
        self.pages.append(self._page_install())
        self.pages.append(self._page_done())

    def _clear_body(self):
        for child in self.body.winfo_children():
            child.pack_forget()

    def _page_welcome(self):
        frame = tk.Frame(self.body, bg='#ffffff')
        tk.Label(
            frame, text='به نصب ریاضی‌یار خوش آمدید',
            font=('Tahoma', 15, 'bold'), bg='#ffffff', fg='#1D3557',
        ).pack(anchor='e', padx=28, pady=(28, 12))
        tk.Label(
            frame, text=CREDIT, font=('Tahoma', 11), bg='#ffffff', fg='#334155',
            wraplength=560, justify='right',
        ).pack(anchor='e', padx=28, pady=8)
        tk.Label(
            frame,
            text='برای ادامه روی «بعدی» بزن.',
            font=('Tahoma', 11), bg='#ffffff', fg='#64748b',
        ).pack(anchor='e', padx=28, pady=(24, 8))
        return frame

    def _page_options(self):
        frame = tk.Frame(self.body, bg='#ffffff')
        tk.Label(
            frame, text='محل نصب و میانبر',
            font=('Tahoma', 15, 'bold'), bg='#ffffff', fg='#1D3557',
        ).pack(anchor='e', padx=28, pady=(28, 12))
        tk.Label(
            frame, text='مسیر نصب:', font=('Tahoma', 11), bg='#ffffff',
        ).pack(anchor='e', padx=28)
        self.path_label = tk.Label(
            frame, text=self.dest_path, font=('Tahoma', 10), bg='#eef6f7',
            fg='#0E8A8A', wraplength=560, justify='right', padx=10, pady=8,
        )
        self.path_label.pack(fill='x', padx=28, pady=8)
        tk.Checkbutton(
            frame, text='ساخت میانبر روی دسکتاپ', variable=self.make_desktop,
            font=('Tahoma', 11), bg='#ffffff', anchor='e',
        ).pack(anchor='e', padx=28, pady=8)
        tk.Checkbutton(
            frame, text='بعد از نصب برنامه اجرا شود', variable=self.launch_after,
            font=('Tahoma', 11), bg='#ffffff', anchor='e',
        ).pack(anchor='e', padx=28, pady=4)
        tk.Label(
            frame,
            text='نیازی به نصب پایتون یا پیش‌نیاز دیگری نیست.',
            font=('Tahoma', 10), bg='#ffffff', fg='#64748b',
        ).pack(anchor='e', padx=28, pady=(20, 8))
        return frame

    def _page_install(self):
        frame = tk.Frame(self.body, bg='#ffffff')
        tk.Label(
            frame, text='در حال نصب...',
            font=('Tahoma', 15, 'bold'), bg='#ffffff', fg='#1D3557',
        ).pack(anchor='e', padx=28, pady=(28, 12))
        self.status = tk.Label(
            frame, textvariable=self.status_text, font=('Tahoma', 11),
            bg='#ffffff', fg='#334155',
        )
        self.status.pack(anchor='e', padx=28, pady=8)
        self.progress = ttk.Progressbar(frame, mode='determinate', length=560)
        self.progress.pack(padx=28, pady=20)
        return frame

    def _page_done(self):
        frame = tk.Frame(self.body, bg='#ffffff')
        tk.Label(
            frame, text='نصب تمام شد',
            font=('Tahoma', 15, 'bold'), bg='#ffffff', fg='#1D3557',
        ).pack(anchor='e', padx=28, pady=(28, 12))
        self.done_label = tk.Label(
            frame,
            text='ریاضی‌یار با موفقیت نصب شد.\nمیانبر Riaziyar روی دسکتاپ آماده است.',
            font=('Tahoma', 11), bg='#ffffff', fg='#334155',
            justify='right',
        )
        self.done_label.pack(anchor='e', padx=28, pady=8)
        return frame

    def show_page(self, index):
        self.page = index
        self._clear_body()
        self.pages[index].pack(fill='both', expand=True)
        self.btn_back.configure(state='normal' if index > 0 and index < 2 else 'disabled')
        if index == 0:
            self.btn_next.configure(text='بعدی', state='normal')
        elif index == 1:
            self.btn_next.configure(text='نصب', state='normal')
        elif index == 2:
            self.btn_next.configure(text='...', state='disabled')
            self.btn_back.configure(state='disabled')
            self.btn_cancel.configure(state='disabled')
        else:
            self.btn_next.configure(text='پایان', state='normal')
            self.btn_back.configure(state='disabled')
            self.btn_cancel.configure(state='disabled')

    def back(self):
        if self.page > 0 and self.page < 2:
            self.show_page(self.page - 1)

    def next(self):
        if self.page == 0:
            self.show_page(1)
        elif self.page == 1:
            self.show_page(2)
            threading.Thread(target=self.run_install, daemon=True).start()
        elif self.page == 3:
            if self.launch_after.get() and getattr(self, 'installed_exe', None):
                try:
                    os.startfile(self.installed_exe)
                except Exception:
                    pass
            self.destroy()

    def set_progress(self, value, text):
        self.after(0, lambda: self._set_progress(value, text))

    def _set_progress(self, value, text):
        self.status_text.set(text)
        if self.progress is not None:
            self.progress['value'] = value

    def run_install(self):
        try:
            self.set_progress(10, 'آماده‌سازی فایل‌ها...')
            src = find_app_exe()
            if not src:
                self.after(0, lambda: messagebox.showerror('Setup', 'فایل برنامه پیدا نشد.'))
                self.after(0, self.destroy)
                return
            self.set_progress(35, 'کپی برنامه...')
            dest_dir = self.dest_path
            os.makedirs(dest_dir, exist_ok=True)
            dest = os.path.join(dest_dir, 'Riaziyar.exe')
            shutil.copy2(src, dest)
            self.installed_exe = dest
            self.set_progress(70, 'ساخت میانبر...')
            shortcut_ok = False
            if self.make_desktop.get():
                shortcut_ok = make_shortcut(dest, os.path.join(desktop_dir(), 'Riaziyar.lnk'))
            prog = programs_dir()
            if prog:
                make_shortcut(dest, os.path.join(prog, 'Riaziyar.lnk'))
            self.set_progress(100, 'تمام')
            msg = 'ریاضی‌یار با موفقیت نصب شد.'
            if shortcut_ok:
                msg += '\nمیانبر Riaziyar روی دسکتاپ ساخته شد.'
            else:
                msg += '\nمسیر برنامه:\n' + dest
            self.after(0, lambda: self.done_label.configure(text=msg))
            self.after(0, lambda: self.show_page(3))
        except Exception as exc:
            self.after(0, lambda: messagebox.showerror('Setup', str(exc)))
            self.after(0, self.destroy)


def main():
    app = SetupWizard()
    app.mainloop()


if __name__ == '__main__':
    main()
