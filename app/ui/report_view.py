import customtkinter as ctk

from app.models import Student
from app.services.report import Report
from app.ui.theme import COLORS, font, t


class ReportView(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS['bg'])
        self.app = app
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        head = ctk.CTkFrame(self, fg_color='transparent')
        head.grid(row=0, column=0, sticky='ew', padx=28, pady=(24, 8))
        ctk.CTkLabel(head, text=t('گزارش'), font=font(28, 'bold'), text_color=COLORS['text']).pack(anchor='e')
        self.subtitle = ctk.CTkLabel(head, text='', font=font(16), text_color=COLORS['muted'])
        self.subtitle.pack(anchor='e')

        actions = ctk.CTkFrame(self, fg_color=COLORS['card'], corner_radius=16)
        actions.grid(row=1, column=0, sticky='ew', padx=28, pady=8)
        ctk.CTkButton(
            actions, text=t('ساخت گزارش'), font=font(16), width=150, height=40,
            fg_color=COLORS['primary'], hover_color=COLORS['primary_dark'],
            command=self.build
        ).pack(side='right', padx=10, pady=12)
        ctk.CTkButton(
            actions, text=t('ذخیره فایل متنی'), font=font(16), width=160, height=40,
            fg_color=COLORS['accent'], hover_color='#E08E3D', text_color=COLORS['text'],
            command=self.save
        ).pack(side='right', padx=10, pady=12)
        self.path_label = ctk.CTkLabel(actions, text='', font=font(14), text_color=COLORS['muted'])
        self.path_label.pack(side='right', padx=10)

        self.box = ctk.CTkScrollableFrame(self, fg_color=COLORS['card'], corner_radius=18)
        self.box.grid(row=2, column=0, sticky='nsew', padx=28, pady=12)
        self.box.grid_columnconfigure(0, weight=1)
        self._raw_text = ''

    def on_show(self):
        self.refresh_student()
        if self.app.current_student_id:
            self.build()

    def refresh_student(self):
        sid = self.app.current_student_id
        if not sid:
            self.subtitle.configure(text=t('اول حساب را تنظیم کن'))
        else:
            self.subtitle.configure(text=t(f'{Student.full_name(Student.get(sid))}'))

    def _render(self, content):
        self._raw_text = content
        for child in self.box.winfo_children():
            child.destroy()
        for line in content.split('\n'):
            if not line.strip():
                ctk.CTkLabel(self.box, text=' ', font=font(10), text_color=COLORS['text']).pack(anchor='e', padx=18)
                continue
            is_title = line.startswith('گزارش') or line.startswith('وضعیت') or line.startswith('برنامه') or line.startswith('تهیه')
            ctk.CTkLabel(
                self.box,
                text=t(line),
                font=font(20 if is_title else 17, 'bold' if is_title else 'normal'),
                text_color=COLORS['primary'] if is_title else COLORS['text'],
                justify='right',
                anchor='e',
            ).pack(fill='x', anchor='e', padx=18, pady=2)

    def build(self):
        if not self.app.current_student_id:
            self._render('دانش‌آموزی انتخاب نشده است')
            return
        content = Report.build_text(self.app.current_student_id)
        self._render(content)

    def save(self):
        if not self.app.current_student_id:
            self.path_label.configure(text=t('دانش‌آموز انتخاب نشده'))
            return
        path, content = Report.save(self.app.current_student_id)
        self._render(content)
        self.path_label.configure(text=t('فایل گزارش ذخیره شد'))
