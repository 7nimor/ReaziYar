import customtkinter as ctk

from app.models import Student
from app.ui.theme import COLORS, font, t


class StudentSelectView(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color='transparent')
        self.app = app
        self.grid_columnconfigure(0, weight=1)

        head = ctk.CTkFrame(self, fg_color='transparent')
        head.grid(row=0, column=0, sticky='ew', padx=28, pady=(24, 8))
        ctk.CTkLabel(head, text=t('حساب کاربری'), font=font(28, 'bold'), text_color=COLORS['text']).pack(anchor='e')
        ctk.CTkLabel(head, text=t('این برنامه فقط یک کاربر دارد. نام خودت را اینجا تنظیم کن'), font=font(16), text_color=COLORS['muted']).pack(anchor='e')

        form = ctk.CTkFrame(self, fg_color=COLORS['card'], corner_radius=16)
        form.grid(row=1, column=0, sticky='ew', padx=28, pady=16)
        self.first_name = ctk.CTkEntry(form, placeholder_text=t('نام'), font=font(16), width=180, height=42, justify='right')
        self.first_name.pack(side='right', padx=10, pady=18)
        self.last_name = ctk.CTkEntry(form, placeholder_text=t('نام خانوادگی'), font=font(16), width=200, height=42, justify='right')
        self.last_name.pack(side='right', padx=10, pady=18)
        ctk.CTkButton(
            form, text=t('ذخیره'), font=font(16), width=120, height=42,
            fg_color=COLORS['primary'], hover_color=COLORS['primary_dark'],
            command=self.save
        ).pack(side='right', padx=10, pady=18)

        self.status = ctk.CTkLabel(self, text='', font=font(15), text_color=COLORS['primary'])
        self.status.grid(row=2, column=0, sticky='e', padx=28, pady=8)

        tip = ctk.CTkFrame(self, fg_color=COLORS['card'], corner_radius=16)
        tip.grid(row=3, column=0, sticky='ew', padx=28, pady=8)
        ctk.CTkLabel(
            tip,
            text=t('بعد از ذخیره، از خانه می‌توانی آزمون و تمرین را شروع کنی'),
            font=font(15),
            text_color=COLORS['muted'],
        ).pack(anchor='e', padx=16, pady=16)

    def on_show(self):
        owner = Student.owner()
        self.first_name.delete(0, 'end')
        self.last_name.delete(0, 'end')
        if owner:
            self.first_name.insert(0, owner['first_name'])
            self.last_name.insert(0, owner['last_name'])
            self.app.set_student(owner['id'])

    def save(self):
        first = self.first_name.get().strip()
        last = self.last_name.get().strip()
        if not first or not last:
            self.status.configure(text=t('نام و نام خانوادگی را کامل بنویس'))
            return
        owner = Student.owner()
        if owner:
            Student.update(owner['id'], first, last)
            sid = owner['id']
        else:
            sid = Student.create(first, last)
        self.app.set_student(sid)
        self.status.configure(text=t('حساب ذخیره شد'))
        self.app.show('HomeView')
