import customtkinter as ctk

from app.models import Student
from app.ui.theme import COLORS, font, t


class WelcomeOverlay(ctk.CTkFrame):
    def __init__(self, app):
        super().__init__(app, fg_color=COLORS['bg'], corner_radius=0)
        self.app = app
        self.place(x=0, y=0, relwidth=1, relheight=1)
        self.lift()

        wrap = ctk.CTkFrame(self, fg_color='transparent')
        wrap.place(relx=0.5, rely=0.5, anchor='center')

        ctk.CTkLabel(wrap, text=t('ریاضی‌یار'), font=font(34, 'bold'), text_color=COLORS['primary']).pack(pady=(0, 6))
        ctk.CTkLabel(wrap, text=t('پایه ششم'), font=font(15), text_color=COLORS['muted']).pack(pady=(0, 18))

        card = ctk.CTkFrame(wrap, fg_color=COLORS['card'], corner_radius=20, width=520)
        card.pack()
        card.pack_propagate(False)
        card.configure(width=520, height=360)

        inner = ctk.CTkFrame(card, fg_color='transparent')
        inner.pack(fill='both', expand=True, padx=24, pady=22)

        ctk.CTkLabel(inner, text=t('👋 خوش آمدی قهرمان'), font=font(24, 'bold'), text_color=COLORS['text']).pack(anchor='e', pady=(4, 8))
        ctk.CTkLabel(
            inner,
            text=t('اول اسم خودت را بنویس تا ستاره‌ها و گزارشت مال خودت باشد'),
            font=font(14),
            text_color=COLORS['muted'],
            wraplength=450,
            justify='right',
        ).pack(anchor='e', pady=(0, 14))

        form = ctk.CTkFrame(inner, fg_color='transparent')
        form.pack(fill='x', pady=4)
        form.grid_columnconfigure((0, 1), weight=1, uniform='a')
        self.first_name = ctk.CTkEntry(form, placeholder_text=t('نام'), font=font(16), height=44, justify='right')
        self.first_name.grid(row=0, column=1, sticky='ew', padx=(6, 0))
        self.last_name = ctk.CTkEntry(form, placeholder_text=t('نام خانوادگی'), font=font(16), height=44, justify='right')
        self.last_name.grid(row=0, column=0, sticky='ew', padx=(0, 6))

        self.status = ctk.CTkLabel(inner, text='', font=font(14), text_color=COLORS['danger'])
        self.status.pack(anchor='e', pady=6)

        ctk.CTkButton(
            inner,
            text=t('بزن بریم'),
            font=font(17, 'bold'),
            height=44,
            fg_color=COLORS['primary'],
            hover_color=COLORS['primary_dark'],
            command=self.save,
        ).pack(fill='x', pady=(8, 0))

        self.first_name.focus_set()
        self.bind_all('<Return>', self._on_return)

    def _on_return(self, _event=None):
        if self.winfo_exists():
            self.save()

    def save(self):
        first = self.first_name.get().strip()
        last = self.last_name.get().strip()
        if not first or not last:
            self.status.configure(text=t('نام و نام خانوادگی را کامل بنویس'))
            return
        try:
            self.unbind_all('<Return>')
        except Exception:
            pass
        sid = self.app.current_student_id or Student.ensure_owner()
        Student.update(sid, first, last)
        self.app.set_student(sid)
        self.app.show('HomeView')
        self.destroy()
