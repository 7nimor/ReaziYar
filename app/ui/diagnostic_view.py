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
        self.chapter_id = None
        self.chapter_title = ''
        self.mode = 'pick'
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        head = ctk.CTkFrame(self, fg_color='transparent')
        head.grid(row=0, column=0, sticky='ew', padx=28, pady=(24, 8))
        ctk.CTkLabel(head, text=t('آزمون فصل‌به‌فصل'), font=font(28, 'bold'), text_color=COLORS['text']).pack(anchor='e')
        self.subtitle = ctk.CTkLabel(
            head,
            text=t('یک فصل را انتخاب کن. روی هر کارت می‌بینی کدام فصل را شرکت کردی.'),
            font=font(15),
            text_color=COLORS['muted'],
        )
        self.subtitle.pack(anchor='e')

        self.pick = ctk.CTkScrollableFrame(self, fg_color='transparent')
        self.pick.grid(row=1, column=0, sticky='nsew', padx=20, pady=8)
        self.pick.grid_columnconfigure((0, 1, 2), weight=1)

        self.body = ctk.CTkFrame(self, fg_color=COLORS['card'], corner_radius=18)
        self.body.grid(row=1, column=0, sticky='nsew', padx=28, pady=12)
        self.body.grid_columnconfigure(0, weight=1)
        self.progress = ctk.CTkLabel(self.body, text='', font=font(15), text_color=COLORS['muted'])
        self.progress.pack(anchor='e', padx=20, pady=(18, 4))
        self.bar = ctk.CTkProgressBar(self.body, width=420, height=12, progress_color=COLORS['primary'])
        self.bar.pack(anchor='e', padx=20, pady=6)
        self.bar.set(0)
        self.q_label = ctk.CTkLabel(
            self.body,
            text='',
            font=font(24, 'bold'),
            text_color=COLORS['text'],
            wraplength=720,
            justify='center',
        )
        self.q_label.pack(padx=20, pady=16)
        self.answer_entry = ctk.CTkEntry(self.body, font=font(18), width=320, height=48, justify='center')
        self.answer_entry.pack(pady=8)
        self.choice_frame = ctk.CTkFrame(self.body, fg_color='transparent')
        self.choice_frame.pack(pady=8)
        self.feedback = ctk.CTkLabel(self.body, text='', font=font(17), text_color=COLORS['primary'])
        self.feedback.pack(pady=10)
        actions = ctk.CTkFrame(self.body, fg_color='transparent')
        actions.pack(pady=(4, 18))
        self.submit_btn = ctk.CTkButton(
            actions, text=t('ثبت پاسخ'), font=font(16), width=140, height=40,
            fg_color=COLORS['accent'], hover_color='#E08E3D', text_color=COLORS['text'],
            command=self.submit,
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
            self.subtitle.configure(text=t(f'{Student.full_name(Student.get(sid))} | فصل را انتخاب کن'))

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
        cheer = ctk.CTkFrame(self.pick, fg_color=COLORS['card'], corner_radius=16)
        cheer.grid(row=0, column=0, columnspan=3, sticky='ew', padx=8, pady=(4, 12))
        ctk.CTkLabel(cheer, text=t('🎯 فصل‌ها منتظرن!'), font=font(18, 'bold'), text_color=COLORS['primary']).pack(anchor='e', padx=16, pady=(14, 4))
        ctk.CTkLabel(
            cheer,
            text=t('یکی رو انتخاب کن و ستاره جمع کن؛ هر فصل یه ماجراجویی جدیده'),
            font=font(14),
            text_color=COLORS['muted'],
        ).pack(anchor='e', padx=16, pady=(0, 14))

        chapters = Mastery.curriculum()['chapters']
        counts = Diagnostic.chapter_counts()
        progress = Diagnostic.chapter_progress(sid)
        for i, ch in enumerate(chapters):
            info = progress.get(ch['id'])
            count = counts.get(ch['id'], 0)
            skills = '، '.join(s['title'] for s in ch['skills'][:3])
            done = bool(info and info.get('done'))
            border = '#9fd6cf' if done else '#e8d5c4'
            fg = '#eefaf8' if done else '#fff8f0'
            card = ctk.CTkFrame(self.pick, fg_color=fg, corner_radius=16, border_width=1, border_color=border)
            r, c = 1 + i // 3, i % 3
            card.grid(row=r, column=c, sticky='nsew', padx=8, pady=8)
            head = ctk.CTkFrame(card, fg_color='transparent')
            head.pack(fill='x', padx=14, pady=(12, 2))
            ctk.CTkLabel(head, text=t(f'فصل {tn(ch["order"])}'), font=font(13), text_color=COLORS['primary']).pack(side='right')
            if done:
                ctk.CTkLabel(head, text=t('✓'), font=font(14, 'bold'), text_color=COLORS['success']).pack(side='left')
            ctk.CTkLabel(card, text=t(ch['title']), font=font(18, 'bold'), text_color=COLORS['text']).pack(anchor='e', padx=14, pady=2)
            ctk.CTkLabel(card, text=t(f'{skills} | بانک: {tn(count)} سؤال'), font=font(13), text_color=COLORS['muted'], wraplength=260, justify='right').pack(anchor='e', padx=14, pady=4)
            if done:
                status = f'شرکت کردی | {tn(info["answered"])} سؤال | {tn(info["correct"])} درست'
                color = COLORS['success']
                btn = 'آزمون دوباره'
            else:
                status = 'هنوز شرکت نکردی'
                color = COLORS['accent']
                btn = 'شروع آزمون این فصل'
            ctk.CTkLabel(card, text=t(status), font=font(13, 'bold'), text_color=color).pack(anchor='e', padx=14, pady=6)
            if done:
                ctk.CTkLabel(card, text=t(f'نمره {tn(info["percent"])}٪'), font=font(12), text_color=COLORS['muted']).pack(anchor='e', padx=14)
                bar = ctk.CTkProgressBar(card, height=8, progress_color=COLORS['primary'])
                bar.pack(fill='x', padx=14, pady=(4, 8))
                bar.set((info['percent'] or 0) / 100)
            ctk.CTkButton(
                card, text=t(btn), font=font(14), height=36,
                fg_color=COLORS['accent2'] if done else COLORS['primary'],
                hover_color=COLORS['primary_dark'],
                command=lambda cid=ch['id'], title=ch['title']: self.start_chapter(cid, title),
            ).pack(anchor='e', padx=14, pady=(4, 14))

        combo = progress.get('combo')
        combo_card = ctk.CTkFrame(self.pick, fg_color=COLORS['card'], corner_radius=16)
        combo_card.grid(row=4, column=0, columnspan=3, sticky='ew', padx=8, pady=16)
        ctk.CTkLabel(combo_card, text=t('آزمون ترکیبی'), font=font(18, 'bold'), text_color=COLORS['text']).pack(anchor='e', padx=16, pady=(14, 4))
        ctk.CTkLabel(
            combo_card,
            text=t('اگر می‌خواهی از همه فصل‌ها با تمرکز روی ضعف‌ها آزمون بدهی'),
            font=font(14),
            text_color=COLORS['muted'],
        ).pack(anchor='e', padx=16, pady=2)
        if combo and combo.get('done'):
            combo_line = f'قبلاً شرکت کردی: {tn(combo["answered"])} سؤال | نمره {tn(combo["percent"])}٪'
            combo_btn = 'آزمون ترکیبی دوباره'
        else:
            combo_line = 'هنوز در آزمون ترکیبی شرکت نکردی'
            combo_btn = 'شروع آزمون ترکیبی'
        ctk.CTkLabel(combo_card, text=t(combo_line), font=font(13), text_color=COLORS['muted']).pack(anchor='e', padx=16, pady=4)
        ctk.CTkButton(
            combo_card, text=t(combo_btn), font=font(15), height=38,
            fg_color=COLORS['accent2'], hover_color=COLORS['primary'],
            command=lambda: self.start_chapter(None, 'آزمون ترکیبی'),
        ).pack(anchor='e', padx=16, pady=(6, 16))

    def start_chapter(self, chapter_id, title):
        if not self.app.current_student_id:
            return
        if chapter_id:
            questions = Diagnostic.chapter_exam(chapter_id, count=10)
        else:
            questions = Diagnostic.quick_quiz(self.app.current_student_id, count=12)
        if not questions:
            return
        self.chapter_id = chapter_id
        self.chapter_title = title
        self.questions = questions
        self.index = 0
        self.correct_count = 0
        self.session_id = Session.create(self.app.current_student_id, 'diagnostic', chapter_id)
        self.mode = 'quiz'
        self.pick.grid_remove()
        self.body.grid()
        self.feedback.configure(text='')
        self.submit_btn.configure(state='normal')
        self.show_question()

    def start_quick(self):
        self.start_chapter(None, 'آزمون ترکیبی')

    def show_question(self):
        for child in self.choice_frame.winfo_children():
            child.destroy()
        if self.index >= len(self.questions):
            self.finish()
            return
        q = self.questions[self.index]
        total = len(self.questions)
        self.progress.configure(text=t(f'{self.chapter_title} | سؤال {tn(self.index + 1)} از {tn(total)}'))
        self.bar.set((self.index) / total if total else 0)
        self.q_label.configure(text=t(q['text']))
        self.answer_entry.delete(0, 'end')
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
            Star.add(self.app.current_student_id, 1)
            self.feedback.configure(text=t(f'⭐ آفرین! {q.get("feedback", "")}'), text_color=COLORS['success'])
        else:
            self.feedback.configure(
                text=t(f'🌱 پاسخ درست: {q["answer"]} — {q.get("feedback", "")}'),
                text_color=COLORS['danger'],
            )
        self.index += 1
        self.after(700, self.show_question)

    def finish(self):
        Session.finish(self.session_id)
        total = len(self.questions)
        percent = int(round((self.correct_count / total) * 100)) if total else 0
        self.submit_btn.configure(state='disabled')
        self.bar.set(1)
        if percent >= 80:
            message = 'عالی بود. می‌توانی سراغ فصل بعدی بروی.'
        elif percent >= 50:
            message = 'خوب بود. بهتر است تمرین همین فصل را هم بزنی.'
        else:
            message = 'اشکالی ندارد. برو تمرین همین فصل را شروع کن.'
        self.q_label.configure(text=t(f'نتیجه {self.chapter_title}: {tn(self.correct_count)} از {tn(total)} | {tn(percent)}٪'))
        self.progress.configure(text=t('آزمون تمام شد'))
        self.feedback.configure(text=t(message), text_color=COLORS['primary'])
        self.after(1200, self.back_to_pick)
