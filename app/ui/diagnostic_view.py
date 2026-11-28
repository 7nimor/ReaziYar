import customtkinter as ctk

from app.helper import answers_match
from app.models import Student, Session, Answer, Star
from app.services.diagnostic import Diagnostic
from app.services.mastery import Mastery
from app.ui.theme import COLORS, font, t, tn


class DiagnosticView(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS['bg'])
        self.app = app
        self.questions = []
        self.index = 0
        self.session_id = None
        self.correct_count = 0
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        head = ctk.CTkFrame(self, fg_color='transparent')
        head.grid(row=0, column=0, sticky='ew', padx=28, pady=(24, 8))
        ctk.CTkLabel(head, text=t('آزمون'), font=font(28, 'bold'), text_color=COLORS['text']).pack(anchor='e')
        self.subtitle = ctk.CTkLabel(head, text='', font=font(16), text_color=COLORS['muted'])
        self.subtitle.pack(anchor='e')

        controls = ctk.CTkFrame(self, fg_color=COLORS['card'], corner_radius=16)
        controls.grid(row=1, column=0, sticky='ew', padx=28, pady=8)
        chapters = ['همه فصل‌ها'] + [c['title'] for c in Mastery.curriculum()['chapters']]
        self.chapter_ids = [None] + [c['id'] for c in Mastery.curriculum()['chapters']]
        self.chapter_menu = ctk.CTkOptionMenu(controls, values=[t(c) for c in chapters], font=font(15), width=220)
        self.chapter_menu.pack(side='right', padx=10, pady=12)
        self.chapter_menu.set(t('همه فصل‌ها'))
        ctk.CTkButton(
            controls, text=t('شروع آزمون'), font=font(18, 'bold'), width=180, height=44,
            fg_color=COLORS['primary'], hover_color=COLORS['primary_dark'],
            command=self.start_quick
        ).pack(side='right', padx=8, pady=12)
        ctk.CTkButton(
            controls, text=t('آزمون یک فصل'), font=font(15), width=150, height=44,
            fg_color=COLORS['accent2'], hover_color=COLORS['primary'],
            command=self.start_chapter
        ).pack(side='right', padx=8, pady=12)

        self.body = ctk.CTkFrame(self, fg_color=COLORS['card'], corner_radius=18)
        self.body.grid(row=2, column=0, sticky='nsew', padx=28, pady=12)
        self.body.grid_columnconfigure(0, weight=1)
        self.progress = ctk.CTkLabel(self.body, text='', font=font(15), text_color=COLORS['muted'])
        self.progress.pack(anchor='e', padx=20, pady=(18, 4))
        self.q_label = ctk.CTkLabel(
            self.body,
            text=t('دکمه شروع آزمون را بزن تا سؤال‌ها بیاید'),
            font=font(20, 'bold'),
            text_color=COLORS['text'],
            wraplength=900,
            justify='right',
        )
        self.q_label.pack(anchor='e', padx=20, pady=12)
        self.answer_entry = ctk.CTkEntry(self.body, font=font(18), width=320, height=42, justify='center')
        self.answer_entry.pack(pady=8)
        self.choice_frame = ctk.CTkFrame(self.body, fg_color='transparent')
        self.choice_frame.pack(pady=4)
        self.feedback = ctk.CTkLabel(self.body, text='', font=font(16), text_color=COLORS['primary'])
        self.feedback.pack(pady=8)
        self.submit_btn = ctk.CTkButton(
            self.body, text=t('ثبت پاسخ'), font=font(16), width=140, height=40,
            fg_color=COLORS['accent'], hover_color='#E08E3D', text_color=COLORS['text'],
            command=self.submit
        )
        self.submit_btn.pack(pady=(4, 20))
        self.submit_btn.configure(state='disabled')
        self.answer_entry.bind('<Return>', lambda e: self.submit())

    def on_show(self):
        self.refresh_student()

    def refresh_student(self):
        sid = self.app.current_student_id
        if not sid:
            self.subtitle.configure(text=t('اول حساب را تنظیم کن'))
        else:
            self.subtitle.configure(text=t(f'{Student.full_name(Student.get(sid))}'))

    def _selected_chapter(self):
        values = self.chapter_menu._values
        current = self.chapter_menu.get()
        idx = values.index(current) if current in values else 0
        return self.chapter_ids[idx]

    def start_quick(self):
        if not self.app.current_student_id:
            self.feedback.configure(text=t('اول حساب را تنظیم کن'), text_color=COLORS['danger'])
            return
        self.questions = Diagnostic.quick_quiz(self.app.current_student_id, count=12)
        self._begin('diagnostic')

    def start_chapter(self):
        if not self.app.current_student_id:
            self.feedback.configure(text=t('اول حساب را تنظیم کن'), text_color=COLORS['danger'])
            return
        chapter_id = self._selected_chapter()
        if chapter_id is None:
            self.questions = Diagnostic.build_quiz(None, per_skill=1)[:14]
        else:
            self.questions = Diagnostic.build_quiz(chapter_id, per_skill=3)
        self._begin('diagnostic', chapter_id)

    def _begin(self, mode, chapter_id=None):
        self.index = 0
        self.correct_count = 0
        self.session_id = Session.create(self.app.current_student_id, mode, chapter_id)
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
        self.progress.configure(text=t(f'سؤال {tn(self.index + 1)} از {tn(len(self.questions))}'))
        self.q_label.configure(text=t(q['text']))
        self.answer_entry.delete(0, 'end')
        self.selected_choice = None
        if q.get('choices'):
            self.answer_entry.pack_forget()
            for choice in q['choices']:
                ctk.CTkButton(
                    self.choice_frame, text=t(choice), font=font(15), width=120,
                    fg_color=COLORS['bar_bg'], text_color=COLORS['text'], hover_color=COLORS['accent2'],
                    command=lambda c=choice: self._pick_choice(c)
                ).pack(side='right', padx=6)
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
            Star.add(self.app.current_student_id, 1)
            self.feedback.configure(text=t(f'آفرین! {q.get("feedback", "")}'), text_color=COLORS['success'])
        else:
            self.feedback.configure(
                text=t(f'پاسخ درست: {q["answer"]} — {q.get("feedback", "")}'),
                text_color=COLORS['danger']
            )
        self.index += 1
        self.after(700, self.show_question)

    def finish(self):
        Session.finish(self.session_id)
        total = len(self.questions)
        self.submit_btn.configure(state='disabled')
        self.q_label.configure(text=t(f'پایان آزمون تشخیصی: {tn(self.correct_count)} از {tn(total)} درست'))
        self.progress.configure(text=t('نتیجه ذخیره شد'))
        self.feedback.configure(text=t('حالا برنامه تمرین یا گزارش را ببینید'), text_color=COLORS['primary'])
