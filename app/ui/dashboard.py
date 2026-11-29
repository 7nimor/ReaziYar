import customtkinter as ctk

from app.models import Student, Star, Answer
from app.services.mastery import Mastery
from app.ui.theme import COLORS, font, t, tn, label_color


class DashboardView(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color='transparent')
        self.app = app
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        head = ctk.CTkFrame(self, fg_color='transparent')
        head.grid(row=0, column=0, sticky='ew', padx=28, pady=(24, 8))
        ctk.CTkLabel(head, text=t('داشبورد معلم'), font=font(28, 'bold'), text_color=COLORS['text']).pack(anchor='e')
        self.subtitle = ctk.CTkLabel(head, text='', font=font(15), text_color=COLORS['muted'])
        self.subtitle.pack(anchor='e')

        self.top = ctk.CTkFrame(self, fg_color='transparent')
        self.top.grid(row=1, column=0, sticky='ew', padx=20, pady=4)
        self.top.grid_columnconfigure(0, weight=1)
        self.top.grid_columnconfigure(1, weight=1)

        self.class_card = ctk.CTkScrollableFrame(self.top, fg_color=COLORS['card'], corner_radius=16, height=220)
        self.class_card.grid(row=0, column=1, sticky='nsew', padx=8, pady=8)
        self.student_card = ctk.CTkScrollableFrame(self.top, fg_color=COLORS['card'], corner_radius=16, height=220)
        self.student_card.grid(row=0, column=0, sticky='nsew', padx=8, pady=8)

        self.map_card = ctk.CTkScrollableFrame(self, fg_color=COLORS['card'], corner_radius=16)
        self.map_card.grid(row=2, column=0, sticky='nsew', padx=28, pady=12)

    def on_show(self):
        self.refresh_student()
        self.render()

    def refresh_student(self):
        sid = self.app.current_student_id
        if sid:
            self.subtitle.configure(text=t(f'تمرکز فعلی: {Student.full_name(Student.get(sid))}'))
        else:
            self.subtitle.configure(text=t('یک دانش‌آموز انتخاب کنید تا نقشه ضعف او را ببینید'))

    def render(self):
        for box in (self.class_card, self.student_card, self.map_card):
            for child in box.winfo_children():
                child.destroy()

        ctk.CTkLabel(self.class_card, text=t('ضعف‌های مشترک کلاس'), font=font(18, 'bold'), text_color=COLORS['text']).pack(anchor='e', padx=12, pady=10)
        for item in Mastery.class_weaknesses()[:8]:
            row = ctk.CTkFrame(self.class_card, fg_color=COLORS['bar_bg'], corner_radius=10)
            row.pack(fill='x', padx=10, pady=4)
            ctk.CTkLabel(
                row,
                text=t(f'{item["skill_title"]} ({item["chapter_title"]}) — {tn(item["avg_percent"])}٪'),
                font=font(16),
                text_color=label_color(item['label']),
            ).pack(anchor='e', padx=10, pady=8)

        ctk.CTkLabel(self.student_card, text=t('وضعیت دانش‌آموزان'), font=font(18, 'bold'), text_color=COLORS['text']).pack(anchor='e', padx=12, pady=10)
        for student in Student.all():
            chapters = Mastery.chapter_summary(student['id'])
            avg = int(sum(c['percent'] for c in chapters) / len(chapters)) if chapters else 0
            label = 'ضعیف' if avg < 50 else ('متوسط' if avg < 80 else 'قوی')
            answers = Answer.by_student(student['id'])
            row = ctk.CTkFrame(self.student_card, fg_color=COLORS['bar_bg'], corner_radius=10)
            row.pack(fill='x', padx=10, pady=4)
            ctk.CTkButton(
                row, text=t('نمایش'), width=70, height=28, font=font(13),
                fg_color=COLORS['primary'], command=lambda sid=student['id']: self.focus_student(sid)
            ).pack(side='left', padx=8, pady=8)
            ctk.CTkLabel(
                row,
                text=t(f'{Student.full_name(student)} | {tn(avg)}٪ | پاسخ {tn(len(answers))} | ستاره {tn(Star.get(student["id"]))} | {label}'),
                font=font(16),
                text_color=label_color(label),
            ).pack(side='right', padx=10, pady=8)

        sid = self.app.current_student_id
        ctk.CTkLabel(self.map_card, text=t('نقشه ضعف فصل‌ها و مهارت‌ها'), font=font(18, 'bold'), text_color=COLORS['text']).pack(anchor='e', padx=12, pady=10)
        if not sid:
            ctk.CTkLabel(self.map_card, text=t('دانش‌آموزی انتخاب نشده است'), font=font(15), text_color=COLORS['muted']).pack(anchor='e', padx=12, pady=8)
            return
        for chapter in Mastery.chapter_summary(sid):
            block = ctk.CTkFrame(self.map_card, fg_color=COLORS['bar_bg'], corner_radius=12)
            block.pack(fill='x', padx=10, pady=6)
            ctk.CTkLabel(
                block,
                text=t(f'{chapter["chapter_title"]} — {tn(chapter["percent"])}٪ ({chapter["label"]})'),
                font=font(16, 'bold'),
                text_color=label_color(chapter['label']),
            ).pack(anchor='e', padx=12, pady=(10, 4))
            bar = ctk.CTkProgressBar(block, width=420, height=12, progress_color=label_color(chapter['label']))
            bar.pack(anchor='e', padx=12, pady=4)
            bar.set(max(0.02, chapter['score']))
            for skill in chapter['skills']:
                ctk.CTkLabel(
                    block,
                    text=t(f'{skill["skill_title"]}: {tn(skill["percent"])}٪ | تمرین پیشنهادی: {tn(skill["needed_practice"])}'),
                    font=font(15),
                    text_color=COLORS['text'],
                ).pack(anchor='e', padx=16, pady=2)
            ctk.CTkLabel(block, text='', height=6).pack()

    def focus_student(self, student_id):
        self.app.set_student(student_id)
        self.refresh_student()
        self.render()
