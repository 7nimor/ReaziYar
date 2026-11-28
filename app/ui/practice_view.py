import customtkinter as ctk

from app.helper import answers_match
from app.models import Student, Session, Answer, Star
from app.services.practice_plan import PracticePlan
from app.ui.theme import COLORS, font, t, tn, label_color


class PracticeView(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS['bg'])
        self.app = app
        self.plan = None
        self.questions = []
        self.index = 0
        self.session_id = None
        self.correct_count = 0
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        head = ctk.CTkFrame(self, fg_color='transparent')
        head.grid(row=0, column=0, sticky='ew', padx=28, pady=(24, 8))
        ctk.CTkLabel(head, text=t('تمرین'), font=font(28, 'bold'), text_color=COLORS['text']).pack(anchor='e')
        self.subtitle = ctk.CTkLabel(head, text='', font=font(15), text_color=COLORS['muted'])
        self.subtitle.pack(anchor='e')

        top = ctk.CTkFrame(self, fg_color='transparent')
        top.grid(row=1, column=0, sticky='ew', padx=20, pady=4)
        top.grid_columnconfigure(0, weight=1)
        top.grid_columnconfigure(1, weight=1)

        self.plan_card = ctk.CTkScrollableFrame(top, fg_color=COLORS['card'], corner_radius=16, height=180)
        self.plan_card.grid(row=0, column=1, sticky='nsew', padx=8, pady=8)
        self.summary = ctk.CTkFrame(top, fg_color=COLORS['card'], corner_radius=16, height=180)
        self.summary.grid(row=0, column=0, sticky='nsew', padx=8, pady=8)
        self.summary_label = ctk.CTkLabel(self.summary, text=t('برنامه تمرین اینجا دیده می‌شود'), font=font(16), text_color=COLORS['text'], justify='right')
        self.summary_label.pack(padx=16, pady=16, anchor='e')
        ctk.CTkButton(
            self.summary, text=t('ساخت برنامه امروز'), font=font(15), width=160,
            fg_color=COLORS['primary'], hover_color=COLORS['primary_dark'],
            command=self.build_plan
        ).pack(pady=8)
        ctk.CTkButton(
            self.summary, text=t('شروع ۱۰ تمرین'), font=font(15), width=160,
            fg_color=COLORS['accent'], hover_color='#E08E3D', text_color=COLORS['text'],
            command=self.start_pack
        ).pack(pady=(0, 14))

        self.body = ctk.CTkFrame(self, fg_color=COLORS['card'], corner_radius=18)
        self.body.grid(row=2, column=0, sticky='nsew', padx=28, pady=12)
        self.progress = ctk.CTkLabel(self.body, text='', font=font(14), text_color=COLORS['muted'])
        self.progress.pack(anchor='e', padx=20, pady=(18, 4))
        self.q_label = ctk.CTkLabel(self.body, text=t('ابتدا برنامه تمرین را بسازید'), font=font(22, 'bold'), text_color=COLORS['text'], wraplength=900, justify='right')
        self.q_label.pack(anchor='e', padx=20, pady=12)
        self.answer_entry = ctk.CTkEntry(self.body, font=font(18), width=320, height=42, justify='center')
        self.answer_entry.pack(pady=8)
        self.feedback = ctk.CTkLabel(self.body, text='', font=font(16), text_color=COLORS['primary'])
        self.feedback.pack(pady=8)
        self.stars_label = ctk.CTkLabel(self.body, text='', font=font(15), text_color=COLORS['accent'])
        self.stars_label.pack(pady=4)
        self.submit_btn = ctk.CTkButton(
            self.body, text=t('ثبت پاسخ'), font=font(16), width=140, height=40,
            fg_color=COLORS['accent2'], hover_color=COLORS['primary'],
            command=self.submit, state='disabled'
        )
        self.submit_btn.pack(pady=(4, 20))
        self.answer_entry.bind('<Return>', lambda e: self.submit())

    def on_show(self):
        self.refresh_student()
        if self.app.current_student_id:
            self.build_plan()

    def refresh_student(self):
        sid = self.app.current_student_id
        if not sid:
            self.subtitle.configure(text=t('اول حساب را تنظیم کن'))
        else:
            self.subtitle.configure(text=t(f'{Student.full_name(Student.get(sid))} | ستاره: {tn(Star.get(sid))}'))

    def build_plan(self):
        if not self.app.current_student_id:
            self.summary_label.configure(text=t('حساب تنظیم نشده است'))
            return
        self.plan = PracticePlan.build(self.app.current_student_id)
        self.summary_label.configure(text=t(self.plan['message']))
        for child in self.plan_card.winfo_children():
            child.destroy()
        if self.plan.get('locked'):
            ctk.CTkLabel(self.plan_card, text=t('اول آزمون بده'), font=font(18, 'bold'), text_color=COLORS['danger']).pack(anchor='e', padx=10, pady=12)
            return
        ctk.CTkLabel(self.plan_card, text=t('ضعف‌های آزمون'), font=font(16, 'bold'), text_color=COLORS['text']).pack(anchor='e', padx=10, pady=8)
        for item in self.plan['items']:
            row = ctk.CTkFrame(self.plan_card, fg_color=COLORS['bar_bg'], corner_radius=10)
            row.pack(fill='x', padx=8, pady=4)
            ctk.CTkLabel(
                row,
                text=t(f'{item["skill_title"]} | {tn(item["count"])} تمرین | {item["label"]} {tn(item["percent"])}٪'),
                font=font(16),
                text_color=label_color(item['label']),
            ).pack(anchor='e', padx=10, pady=8)

    def start_pack(self):
        if not self.app.current_student_id:
            self.feedback.configure(text=t('اول حساب را تنظیم کن'), text_color=COLORS['danger'])
            return
        pack = PracticePlan.today_pack(self.app.current_student_id, limit=10)
        if pack.get('locked'):
            self.feedback.configure(text=t('تا آزمون ندهی تمرین باز نمی‌شود'), text_color=COLORS['danger'])
            return
        self.questions = pack['questions']
        if not self.questions:
            self.feedback.configure(text=t('سؤالی برای تمرین پیدا نشد'), text_color=COLORS['danger'])
            return
        self.index = 0
        self.correct_count = 0
        self.session_id = Session.create(self.app.current_student_id, 'practice')
        self.submit_btn.configure(state='normal')
        self.show_question()
    def show_question(self):
        if self.index >= len(self.questions):
            self.finish()
            return
        q = self.questions[self.index]
        self.progress.configure(text=t(f'تمرین {tn(self.index + 1)} از {tn(len(self.questions))}'))
        self.q_label.configure(text=t(q['text']))
        self.answer_entry.delete(0, 'end')
        self.feedback.configure(text='')

    def submit(self):
        if self.index >= len(self.questions):
            return
        q = self.questions[self.index]
        user = self.answer_entry.get().strip()
        if not user:
            self.feedback.configure(text=t('پاسخ را وارد کنید'), text_color=COLORS['danger'])
            return
        ok = answers_match(user, q['answer'])
        Answer.add(self.session_id, self.app.current_student_id, q, user, ok)
        if ok:
            self.correct_count += 1
            total = Star.add(self.app.current_student_id, 2)
            self.feedback.configure(text=t(f'عالی! {q.get("feedback", "")}'), text_color=COLORS['success'])
            self.stars_label.configure(text=t(f'ستاره‌ها: {tn(total)}'))
        else:
            self.feedback.configure(
                text=t(f'پاسخ درست: {q["answer"]} — {q.get("feedback", "")}'),
                text_color=COLORS['danger']
            )
        self.index += 1
        self.after(700, self.show_question)

    def finish(self):
        Session.finish(self.session_id)
        self.submit_btn.configure(state='disabled')
        percent, label = PracticePlan.grade(self.correct_count, len(self.questions))
        self.q_label.configure(text=t(f'نمره تمرین: {tn(percent)} | {label}'))
        self.progress.configure(text=t(f'{tn(self.correct_count)} از {tn(len(self.questions))} درست'))
        self.build_plan()
        self.refresh_student()
