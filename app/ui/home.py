import customtkinter as ctk

from app.models import Student, Star, Answer
from app.services.mastery import Mastery
from app.ui.theme import COLORS, font, t, tn, label_color


class HomeView(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS['bg'])
        self.app = app
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.hero = ctk.CTkFrame(self, fg_color=COLORS['card'], corner_radius=20)
        self.hero.grid(row=0, column=0, sticky='ew', padx=28, pady=(28, 12))
        self.title_label = ctk.CTkLabel(self.hero, text=t('سلام'), font=font(34, 'bold'), text_color=COLORS['primary'])
        self.title_label.pack(pady=(22, 6), padx=20, anchor='e')
        self.sub_label = ctk.CTkLabel(self.hero, text='', font=font(17), text_color=COLORS['text'])
        self.sub_label.pack(pady=(0, 16), padx=20, anchor='e')

        actions = ctk.CTkFrame(self.hero, fg_color='transparent')
        actions.pack(pady=(0, 22))
        ctk.CTkButton(
            actions, text=t('شروع آزمون'), font=font(18, 'bold'), width=160, height=48,
            fg_color=COLORS['primary'], hover_color=COLORS['primary_dark'],
            command=self.go_exam
        ).pack(side='right', padx=8)
        ctk.CTkButton(
            actions, text=t('شروع تمرین'), font=font(16), width=150, height=48,
            fg_color=COLORS['accent2'], hover_color=COLORS['primary'],
            command=lambda: app.show('PracticeView')
        ).pack(side='right', padx=8)
        ctk.CTkButton(
            actions, text=t('گزارش'), font=font(16), width=120, height=48,
            fg_color=COLORS['accent'], hover_color='#E08E3D', text_color=COLORS['text'],
            command=lambda: app.show('ReportView')
        ).pack(side='right', padx=8)

        self.stats = ctk.CTkFrame(self, fg_color='transparent')
        self.stats.grid(row=1, column=0, sticky='ew', padx=28, pady=8)
        for i in range(3):
            self.stats.grid_columnconfigure(i, weight=1)
        self.cards = []
        for i, title in enumerate(['ستاره‌ها', 'مهارت‌های ضعیف', 'میانگین']):
            card = ctk.CTkFrame(self.stats, fg_color=COLORS['card'], corner_radius=16, height=120)
            card.grid(row=0, column=i, sticky='ew', padx=8, pady=8)
            ctk.CTkLabel(card, text=t(title), font=font(15), text_color=COLORS['muted']).pack(pady=(18, 4))
            value = ctk.CTkLabel(card, text=t('—'), font=font(30, 'bold'), text_color=COLORS['primary'])
            value.pack(pady=(0, 16))
            self.cards.append(value)

        self.weak_box = ctk.CTkScrollableFrame(self, fg_color=COLORS['card'], corner_radius=16)
        self.weak_box.grid(row=2, column=0, sticky='nsew', padx=28, pady=12)

    def on_show(self):
        self.refresh_student()

    def refresh_student(self):
        sid = self.app.current_student_id or Student.ensure_owner()
        self.app.current_student_id = sid
        for child in self.weak_box.winfo_children():
            child.destroy()

        student = Student.get(sid)
        name = Student.full_name(student)
        stars = Star.get(sid)
        answers = Answer.by_student(sid)
        skills = Mastery.compute_for_student(sid)
        weak = [s for s in skills if s['label'] == 'ضعیف']
        chapters = Mastery.chapter_summary(sid)
        avg = int(sum(c['percent'] for c in chapters) / len(chapters)) if chapters else 0

        self.title_label.configure(text=t(f'سلام {name}'))
        self.sub_label.configure(text=t(f'تا حالا {tn(len(answers))} پاسخ داده‌ای'))
        self.cards[0].configure(text=tn(stars))
        self.cards[1].configure(text=tn(len(weak)))
        self.cards[2].configure(text=tn(f'{avg}%'))

        ctk.CTkLabel(self.weak_box, text=t('نقاط ضعف'), font=font(20, 'bold'), text_color=COLORS['text']).pack(anchor='e', padx=16, pady=(14, 8))
        if not weak:
            ctk.CTkLabel(self.weak_box, text=t('فعلاً ضعف مهمی ثبت نشده. یک آزمون بده.'), font=font(16), text_color=COLORS['muted']).pack(anchor='e', padx=16, pady=8)
        for item in weak[:8]:
            row = ctk.CTkFrame(self.weak_box, fg_color=COLORS['bar_bg'], corner_radius=10)
            row.pack(fill='x', padx=12, pady=4)
            ctk.CTkLabel(
                row,
                text=t(f'{item["skill_title"]} | {item["chapter_title"]} | {tn(item["percent"])}٪ | تمرین پیشنهادی {tn(item["needed_practice"])}'),
                font=font(16),
                text_color=label_color(item['label']),
            ).pack(anchor='e', padx=12, pady=10)

    def go_exam(self):
        self.app.show('DiagnosticView')
        self.after(120, self.app.frames['DiagnosticView'].start_quick)
