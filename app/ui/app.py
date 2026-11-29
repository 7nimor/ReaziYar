import os
import sys
from tkinter import messagebox

import customtkinter as ctk
from PIL import Image, ImageTk

from app.helper import CREDIT_TEXT, ICON_PATH, LOGO_PATH, WRITE_DIR
from app.models import Student
from app.ui.theme import setup_theme, COLORS, font, t
from app.ui.stickers import StickerLayer
from app.ui.home import HomeView
from app.ui.student_select import StudentSelectView
from app.ui.diagnostic_view import DiagnosticView
from app.ui.practice_view import PracticeView
from app.ui.dashboard import DashboardView
from app.ui.report_view import ReportView
from app.ui.welcome import WelcomeOverlay


class RiaziyarApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        setup_theme()
        self.title('ریاضی‌یار ششم')
        self.geometry('1180x760')
        self.minsize(1000, 680)
        self.configure(fg_color=COLORS['bg'])
        self._set_icon()
        self.current_student_id = Student.ensure_owner()
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.container = ctk.CTkFrame(self, fg_color=COLORS['bg'], corner_radius=0)
        self.container.grid(row=0, column=0, sticky='nsew')
        self.container.grid_columnconfigure(0, weight=1)
        self.container.grid_rowconfigure(0, weight=1)
        self.sticker_layer = StickerLayer(self.container)
        self.side = ctk.CTkFrame(self, width=220, fg_color=COLORS['primary'], corner_radius=0)
        self.side.grid(row=0, column=1, sticky='nsw')
        self.side.grid_propagate(False)
        self._build_sidebar()
        self.frames = {}
        for View in (HomeView, StudentSelectView, DiagnosticView, PracticeView, DashboardView, ReportView):
            frame = View(self.container, self)
            self.frames[View.__name__] = frame
            frame.grid(row=0, column=0, sticky='nsew')
        self.sticker_layer.lower()
        self.set_student(self.current_student_id)
        self.show('HomeView')
        self.after(300, self._show_welcome_if_needed)
        self.after(700, self._ensure_desktop_shortcut)

    def _set_icon(self):
        if os.path.exists(ICON_PATH):
            try:
                self.iconbitmap(ICON_PATH)
            except Exception:
                pass
        if os.path.exists(LOGO_PATH):
            try:
                img = Image.open(LOGO_PATH).resize((64, 64))
                self._logo_img = ImageTk.PhotoImage(img)
                self.iconphoto(True, self._logo_img)
            except Exception:
                pass

    def _show_welcome_if_needed(self):
        student = Student.get(self.current_student_id) if self.current_student_id else Student.owner()
        if Student.needs_welcome(student):
            WelcomeOverlay(self)
            return
        flag = os.path.join(WRITE_DIR, '.riaziyar_credit_shown')
        if os.path.exists(flag):
            return
        messagebox.showinfo('ریاضی‌یار ششم', CREDIT_TEXT)
        try:
            with open(flag, 'w', encoding='utf-8') as f:
                f.write('1')
        except Exception:
            pass

    def _ensure_desktop_shortcut(self):
        if sys.platform != 'win32' or not getattr(sys, 'frozen', False):
            return
        flag = os.path.join(WRITE_DIR, '.riaziyar_shortcut_ok')
        if os.path.exists(flag):
            return
        try:
            import ctypes
            import subprocess
            buf = ctypes.create_unicode_buffer(260)
            ctypes.windll.shell32.SHGetFolderPathW(None, 0, None, 0, buf)
            desk = buf.value if buf.value else os.path.join(os.path.expanduser('~'), 'Desktop')
            target = sys.executable
            link = os.path.join(desk, 'Riaziyar.lnk')
            ps = (
                "$ws = New-Object -ComObject WScript.Shell; "
                f"$s = $ws.CreateShortcut('{link.replace(chr(39), chr(39)+chr(39))}'); "
                f"$s.TargetPath = '{target.replace(chr(39), chr(39)+chr(39))}'; "
                f"$s.WorkingDirectory = '{os.path.dirname(target).replace(chr(39), chr(39)+chr(39))}'; "
                f"$s.IconLocation = '{target.replace(chr(39), chr(39)+chr(39))}'; "
                "$s.Save()"
            )
            subprocess.run(
                ['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', ps],
                check=False,
                creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
                timeout=20,
            )
            with open(flag, 'w', encoding='utf-8') as f:
                f.write('1')
        except Exception:
            pass

    def _build_sidebar(self):
        for child in self.side.winfo_children():
            child.destroy()
        ctk.CTkLabel(self.side, text=t('ریاضی‌یار'), font=font(28, 'bold'), text_color='white').pack(pady=(28, 4))
        self.who_label = ctk.CTkLabel(self.side, text='', font=font(14), text_color='#D7FFFB')
        self.who_label.pack(pady=(0, 24))
        buttons = [
            ('خانه', 'HomeView'),
            ('آزمون', 'DiagnosticView'),
            ('تمرین', 'PracticeView'),
            ('گزارش', 'ReportView'),
            ('حساب', 'StudentSelectView'),
        ]

        for title, name in buttons:
            ctk.CTkButton(
                self.side,
                text=t(title),
                font=font(16),
                fg_color='transparent',
                hover_color=COLORS['primary_dark'],
                anchor='center',
                height=42,
                command=lambda n=name: self.show(n),
            ).pack(fill='x', padx=16, pady=4)
        ctk.CTkLabel(
            self.side,
            text=t('سازنده نیما اورنگی\nشهید نیک‌نژاد · ناحیه ۴ کرج'),
            font=font(12),
            text_color='#B7E8E4',
            justify='center',
        ).pack(side='bottom', pady=16)

    def show(self, name):
        if not self.current_student_id:
            self.current_student_id = Student.ensure_owner()
            self.set_student(self.current_student_id)
        frame = self.frames[name]
        if hasattr(frame, 'on_show'):
            frame.on_show()
        frame.tkraise()
        self.sticker_layer.lower()

    def set_student(self, student_id):
        self.current_student_id = student_id
        student = Student.get(student_id)
        if student:
            self.who_label.configure(text=t(Student.full_name(student)))
        for frame in self.frames.values():
            if hasattr(frame, 'refresh_student'):
                frame.refresh_student()
