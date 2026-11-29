import customtkinter as ctk

from app.helper import answers_match
from app.models import Student, Session, Answer, Star
from app.services.practice_plan import PracticePlan
from app.ui.theme import COLORS, font, t, tn, label_color


class PracticeView(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS['bg'])
        self.app = app
        self.questions = []
        self.index = 0
        self.session_id = None
        self.correct_count = 0
        self.chapter_id = None
        self.chapter_title = ''
        self.mode = 'pick'
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        head = ctk.CTkFrame(self, fg_color='transparent')
        head.grid(row=0, column=0, sticky='ew', padx=28, pady=(24, 8))
        ctk.CTkLabel(head, text=t('تمرین فصل‌به‌فصل'), font=font(28, 'bold'), text_color=COLORS['text']).pack(anchor='e')
        self.subtitle = ctk.CTkLabel(head, text='', font=font(15), text_color=COLORS['muted'])
        self.subtitle.pack(anchor='e')

        self.pick = ctk.CTkScrollableFrame(self, fg_color='transparent')
        self.pick.grid(row=1, column=0, sticky='nsew', padx=20, pady=8)
        self.pick.grid_columnconfigure((0, 1, 2), weight=1)

        self.body = ctk.CTkFrame(self, fg_color=COLORS['card'], corner_radius=18)
        self.body.grid(row=1, column=0, sticky='nsew', padx=28, pady=12)
        self.progress = ctk.CTkLabel(self.body, text='', font=font(14), text_color=COLORS['muted'])
        self.progress.pack(anchor='e', padx=20, pady=(18, 4))
        self.bar = ctk.CTkProgressBar(self.body, width=420, height=12, progress_color=COLORS['accent2'])
        self.bar.pack(anchor='e', padx=20, pady=6)
        self.bar.set(0)
        self.q_label = ctk.CTkLabel(self.body, text='', font=font(24, 'bold'), text_color=COLORS['text'], wraplength=720, justify='center')
        self.q_label.pack(padx=20, pady=16)
        self.answer_entry = ctk.CTkEntry(self.body, font=font(18), width=320, height=48, justify='center')
        self.answer_entry.pack(pady=8)
        self.choice_frame = ctk.CTkFrame(self.body, fg_color='transparent')
        self.choice_frame.pack(pady=8)
        self.feedback = ctk.CTkLabel(self.body, text='', font=font(17), text_color=COLORS['primary'])
        self.feedback.pack(pady=10)
        self.stars_label = ctk.CTkLabel(self.body, text='', font=font(15), text_color=COLORS['accent'])
        self.stars_label.pack(pady=4)
        actions = ctk.CTkFrame(self.body, fg_color='transparent')
        actions.pack(pady=(4, 18))
        self.submit_btn = ctk.CTkButton(
            actions, text=t('ثبت پاسخ'), font=font(16), width=140, height=40,
            fg_color=COLORS['accent2'], hover_color=COLORS['primary'],
            command=self.submit, state='disabled',
        )
        self.submit_btn.pack(side='right', padx=8)
        ctk.CTkButton(
            actions, text=t('انصراف و انتخاب فصل'), font=font(14), width=170, height=40,
            fg_color=COLORS['bar_bg'], text_color=COLORS['text'], hover_color='#cfe6e8',
            command=self.back_to_pick,
        ).pack(side='right', padx=8)
        self.answer_entry.bind('<Return>', lambda e: self.submit())
        self.body.grid_remove()

    def on_show(self):
        self.refresh_student()
        if self.mode == 'pick':
            self.render_pick()

    def refresh_student(self):
        sid = self.app.current_student_id
        if not sid:
            self.subtitle.configure(text=t('اول حساب را تنظیم کن'))
        else:
            self.subtitle.configure(text=t(f'{Student.full_name(Student.get(sid))} | فقط فصل‌های ضعیف آزمون'))

    def back_to_pick(self):
        self.mode = 'pick'
        self.questions = []
        self.body.grid_remove()
        self.pick.grid()
        self.render_pick()

    def render_pick(self):
        self.mode = 'pick'
        self.body.grid_remove()
        self.pick.grid()
        for child in self.pick.winfo_children():
            child.destroy()
        sid = self.app.current_student_id
        if not sid:
            ctk.CTkLabel(self.pick, text=t('اول حساب را تنظیم کن'), font=font(18), text_color=COLORS['danger']).pack(pady=40)
            return
        overview = PracticePlan.chapters_overview(sid)
        cheer = ctk.CTkFrame(self.pick, fg_color=COLORS['card'], corner_radius=16)
        cheer.grid(row=0, column=0, columnspan=3, sticky='ew', padx=8, pady=(4, 12))
        if overview.get('locked'):
            ctk.CTkLabel(cheer, text=t('🔒 اول آزمون، بعد تمرین!'), font=font(18, 'bold'), text_color=COLORS['danger']).pack(anchor='e', padx=16, pady=(14, 4))
            ctk.CTkLabel(
                cheer,
                text=t('مثل بازی مرحله‌به‌مرحله‌ست؛ اول آزمون بده تا تمرین‌ها باز بشن'),
                font=font(14),
                text_color=COLORS['muted'],
            ).pack(anchor='e', padx=16, pady=(0, 14))
            ctk.CTkButton(
                cheer, text=t('رفتن به آزمون'), font=font(15),
                fg_color=COLORS['primary'], hover_color=COLORS['primary_dark'],
                command=lambda: self.app.show('DiagnosticView'),
            ).pack(anchor='e', padx=16, pady=(0, 14))
            return

        ctk.CTkLabel(cheer, text=t('💪 وقت تقویت ضعفه!'), font=font(18, 'bold'), text_color=COLORS['primary']).pack(anchor='e', padx=16, pady=(14, 4))
        ctk.CTkLabel(
            cheer,
            text=t('هر تمرین درست یعنی یه مهارت قوی‌تر؛ بزن بریم'),
            font=font(14),
            text_color=COLORS['muted'],
        ).pack(anchor='e', padx=16, pady=(0, 14))

        chapters = overview.get('chapters') or []
        if not chapters:
            empty = ctk.CTkFrame(self.pick, fg_color=COLORS['card'], corner_radius=16)
            empty.grid(row=1, column=0, columnspan=3, sticky='ew', padx=8, pady=8)
            ctk.CTkLabel(
                empty,
                text=t('در آزمون‌ها هنوز ضعفی ثبت نشده. یک آزمون فصل بده تا تمرین همان فصل باز شود.'),
                font=font(15),
                text_color=COLORS['muted'],
                wraplength=700,
                justify='right',
            ).pack(anchor='e', padx=16, pady=16)
            return

        for i, ch in enumerate(chapters):
            skills = '، '.join(s['skill_title'] for s in ch['skills'][:3])
            card = ctk.CTkFrame(self.pick, fg_color=COLORS['card'], corner_radius=16, border_width=1, border_color='#d5ecee')
            r, c = 1 + i // 3, i % 3
            card.grid(row=r, column=c, sticky='nsew', padx=8, pady=8)
            ctk.CTkLabel(card, text=t(f'فصل {tn(ch["order"])}'), font=font(13), text_color=COLORS['primary']).pack(anchor='e', padx=14, pady=(12, 2))
            ctk.CTkLabel(card, text=t(ch['title']), font=font(18, 'bold'), text_color=COLORS['text']).pack(anchor='e', padx=14, pady=2)
            ctk.CTkLabel(
                card,
                text=t(f'ضعف آزمون: {tn(ch["avg_percent"])}٪ | {tn(ch["weak_count"])} مهارت'),
                font=font(13, 'bold'),
                text_color=label_color(ch['label']),
            ).pack(anchor='e', padx=14, pady=4)
            ctk.CTkLabel(card, text=t(skills), font=font(13), text_color=COLORS['muted'], wraplength=260, justify='right').pack(anchor='e', padx=14, pady=4)
            ctk.CTkButton(
                card, text=t('شروع تمرین این فصل'), font=font(14), height=36,
                fg_color=COLORS['accent2'], hover_color=COLORS['primary'],
                command=lambda cid=ch['id'], title=ch['title']: self.start_chapter(cid, title),
            ).pack(anchor='e', padx=14, pady=(4, 14))

    def start_chapter(self, chapter_id, title):
        pack = PracticePlan.today_pack(self.app.current_student_id, limit=10, chapter_id=chapter_id)
        if pack.get('locked') or not pack.get('questions'):
            self.render_pick()
            return
        self.chapter_id = chapter_id
        self.chapter_title = title
        self.questions = pack['questions']
        self.index = 0
        self.correct_count = 0
        self.session_id = Session.create(self.app.current_student_id, 'practice', chapter_id)
        self.mode = 'quiz'
        self.pick.grid_remove()
        self.body.grid()
        self.submit_btn.configure(state='normal')
        self.feedback.configure(text='')
        self.show_question()

    def show_question(self):
        for child in self.choice_frame.winfo_children():
            child.destroy()
        if self.index >= len(self.questions):
            self.finish()
            return
        q = self.questions[self.index]
        total = len(self.questions)
        self.progress.configure(text=t(f'{self.chapter_title} | تمرین {tn(self.index + 1)} از {tn(total)} | نمره فعلی {tn(self.correct_count)}'))
        self.bar.set(self.index / total if total else 0)
        self.q_label.configure(text=t(q['text']))
        self.answer_entry.delete(0, 'end')
        self.feedback.configure(text='')
        self.selected_choice = None
        if q.get('choices'):
            self.answer_entry.pack_forget()
            for choice in q['choices']:
                ctk.CTkButton(
                    self.choice_frame, text=t(choice), font=font(18, 'bold'), width=130, height=52,
                    fg_color=COLORS['bar_bg'], text_color=COLORS['text'], hover_color=COLORS['accent2'],
                    corner_radius=14,
                    command=lambda c=choice: self._pick_choice(c),
                ).pack(side='right', padx=8, pady=4)
        else:
            if not self.answer_entry.winfo_ismapped():
                self.answer_entry.pack(pady=8)

    def _pick_choice(self, choice):
        self.selected_choice = choice
        self.answer_entry.delete(0, 'end')
        self.answer_entry.insert(0, choice)

    def submit(self):
        if self.index >= len(self.questions):
            return
        q = self.questions[self.index]
        user = self.answer_entry.get().strip()
        if not user and getattr(self, 'selected_choice', None):
            user = self.selected_choice
        if not user:
            self.feedback.configure(text=t('پاسخ را وارد کنید'), text_color=COLORS['danger'])
            return
        ok = answers_match(user, q['answer'])
        Answer.add(self.session_id, self.app.current_student_id, q, user, ok)
        if ok:
            self.correct_count += 1
            total = Star.add(self.app.current_student_id, 2)
            self.feedback.configure(text=t(f'🌟 عالی! {q.get("feedback", "")}'), text_color=COLORS['success'])
            self.stars_label.configure(text=t(f'ستاره‌ها: {tn(total)}'))
        else:
            self.feedback.configure(
                text=t(f'💪 پاسخ درست: {q["answer"]} — {q.get("feedback", "")}'),
                text_color=COLORS['danger'],
            )
        self.index += 1
        self.after(700, self.show_question)

    def finish(self):
        Session.finish(self.session_id)
        self.submit_btn.configure(state='disabled')
        self.bar.set(1)
        percent, label = PracticePlan.grade(self.correct_count, len(self.questions))
        self.q_label.configure(text=t(f'نمره تمرین {self.chapter_title}: {tn(percent)} | {label}'))
        self.progress.configure(text=t(f'{tn(self.correct_count)} از {tn(len(self.questions))} درست'))
        self.refresh_student()
        self.after(1200, self.back_to_pick)
