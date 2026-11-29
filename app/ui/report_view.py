import customtkinter as ctk

from app.models import Student
from app.services.report import Report
from app.ui.theme import COLORS, font, t, tn, label_color


class ReportView(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORS['bg'])
        self.app = app
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        head = ctk.CTkFrame(self, fg_color='transparent')
        head.grid(row=0, column=0, sticky='ew', padx=28, pady=(24, 8))
        ctk.CTkLabel(head, text=t('گزارش پیشرفت'), font=font(28, 'bold'), text_color=COLORS['text']).pack(anchor='e')
        self.subtitle = ctk.CTkLabel(head, text='', font=font(15), text_color=COLORS['muted'])
        self.subtitle.pack(anchor='e')

        self.summary = ctk.CTkFrame(self, fg_color=COLORS['card'], corner_radius=16)
        self.summary.grid(row=1, column=0, sticky='ew', padx=28, pady=8)
        self.summary.grid_columnconfigure((0, 1, 2), weight=1)
        self.stat_labels = []
        for i, title in enumerate(['ستاره‌ها', 'پاسخ‌ها', 'نمره کلی']):
            box = ctk.CTkFrame(self.summary, fg_color=COLORS['bar_bg'], corner_radius=12)
            box.grid(row=0, column=i, sticky='ew', padx=10, pady=12)
            ctk.CTkLabel(box, text=t(title), font=font(13), text_color=COLORS['muted']).pack(pady=(10, 2))
            value = ctk.CTkLabel(box, text='—', font=font(26, 'bold'), text_color=COLORS['primary'])
            value.pack(pady=(0, 10))
            self.stat_labels.append(value)
        actions = ctk.CTkFrame(self.summary, fg_color='transparent')
        actions.grid(row=1, column=0, columnspan=3, sticky='e', padx=10, pady=(0, 12))
        ctk.CTkButton(
            actions,
            text=t('رفتن به تمرین'),
            font=font(14),
            width=130,
            height=36,
            fg_color=COLORS['accent2'],
            hover_color=COLORS['primary'],
            command=lambda: app.show('PracticeView'),
        ).pack(side='right', padx=4)
        ctk.CTkButton(
            actions,
            text=t('آزمون دوباره'),
            font=font(14),
            width=130,
            height=36,
            fg_color=COLORS['accent'],
            hover_color='#E08E3D',
            text_color=COLORS['text'],
            command=lambda: app.show('DiagnosticView'),
        ).pack(side='right', padx=4)
        self.box = ctk.CTkScrollableFrame(self, fg_color='transparent')
        self.box.grid(row=2, column=0, sticky='nsew', padx=20, pady=12)
        self.box.grid_columnconfigure((0, 1), weight=1)

    def on_show(self):
        self.refresh_student()
        if self.app.current_student_id:
            self.build()

    def refresh_student(self):
        sid = self.app.current_student_id
        if not sid:
            self.subtitle.configure(text=t('اول حساب را تنظیم کن'))
        else:
            student = Student.get(sid)
            self.subtitle.configure(text=t(f'{Student.full_name(student)} | کلاس ششم'))

    def build(self):
        for child in self.box.winfo_children():
            child.destroy()
        sid = self.app.current_student_id
        if not sid:
            return
        summary = Report.build_summary(sid)
        cards = Report.build_chapters(sid)
        self.stat_labels[0].configure(text=tn(summary['stars']))
        self.stat_labels[1].configure(text=tn(summary['total']))
        self.stat_labels[2].configure(text=tn(f'{summary["percent"]}%'))
        self.subtitle.configure(text=t(f'{summary["name"]} | کلاس {summary["class_name"]} | تاریخ {summary["date"]}'))

        cheer = ctk.CTkFrame(self.box, fg_color=COLORS['card'], corner_radius=16)
        cheer.grid(row=0, column=0, columnspan=2, sticky='ew', padx=8, pady=(0, 12))
        if summary['percent'] >= 70:
            title, text = '🏆 گزارش درخشان!', 'داری عالی پیش میری؛ فصل‌های ضعیف رو هم جمع کن'
        elif summary['percent'] >= 40:
            title, text = '📈 داری پیشرفت می‌کنی!', 'هر فصل یه داستان داره؛ با تمرین نمره‌ت بالاتر میره'
        else:
            title, text = '🌱 شروع مسیر قهرمانی', 'اول آزمون فصل‌ها، بعد تمرین؛ قدم‌به‌قدم جلو برو'
        ctk.CTkLabel(cheer, text=t(title), font=font(18, 'bold'), text_color=COLORS['primary']).pack(anchor='e', padx=16, pady=(14, 4))
        ctk.CTkLabel(cheer, text=t(text), font=font(14), text_color=COLORS['muted']).pack(anchor='e', padx=16, pady=(0, 14))

        if not cards:
            empty = ctk.CTkFrame(self.box, fg_color=COLORS['card'], corner_radius=16)
            empty.grid(row=1, column=0, columnspan=2, sticky='ew', padx=8, pady=8)
            ctk.CTkLabel(
                empty,
                text=t('هنوز آزمونی یا تمرینی ثبت نشده. اول یک فصل را امتحان کن.'),
                font=font(14),
                text_color=COLORS['muted'],
            ).pack(anchor='e', padx=16, pady=16)
            return
        for i, ch in enumerate(cards):
            card = ctk.CTkFrame(self.box, fg_color=COLORS['card'], corner_radius=16, border_width=1, border_color='#d5ecee')
            r, c = 1 + i // 2, i % 2
            card.grid(row=r, column=c, sticky='nsew', padx=8, pady=8)
            ctk.CTkLabel(card, text=t(f'فصل {tn(ch["order"])}'), font=font(13), text_color=COLORS['primary']).pack(anchor='e', padx=14, pady=(12, 2))
            ctk.CTkLabel(card, text=t(ch['title']), font=font(18, 'bold'), text_color=COLORS['text']).pack(anchor='e', padx=14, pady=2)
            ctk.CTkLabel(card, text=t(ch['hint']), font=font(13), text_color=COLORS['muted'], wraplength=320, justify='right').pack(anchor='e', padx=14, pady=4)
            ctk.CTkLabel(
                card,
                text=t(f'وضعیت: {ch["label"]} | تسلط {tn(ch["percent"])}٪'),
                font=font(14, 'bold'),
                text_color=label_color(ch['label']),
            ).pack(anchor='e', padx=14, pady=4)
            ctk.CTkLabel(
                card,
                text=t(f'آزمون: {tn(ch["exam_sessions"])} بار | {tn(ch["answered"])} سؤال'),
                font=font(13),
                text_color=COLORS['text'],
            ).pack(anchor='e', padx=14, pady=2)
            ctk.CTkLabel(
                card,
                text=t(f'تمرین: {tn(ch["practice_sessions"])} بار | {tn(ch["practice_answered"])} سؤال'),
                font=font(13),
                text_color=COLORS['text'],
            ).pack(anchor='e', padx=14, pady=2)
            bars = ctk.CTkFrame(card, fg_color='transparent')
            bars.pack(fill='x', padx=14, pady=6)
            exam_head = ctk.CTkFrame(bars, fg_color='transparent')
            exam_head.pack(fill='x')
            ctk.CTkLabel(exam_head, text=t('آزمون'), font=font(12), text_color=COLORS['muted']).pack(side='right')
            ctk.CTkLabel(exam_head, text=tn(f'{ch["exam_percent"]}٪'), font=font(12), text_color=COLORS['muted']).pack(side='left')
            exam_bar = ctk.CTkProgressBar(bars, height=9, progress_color=COLORS['primary'])
            exam_bar.pack(fill='x', pady=(2, 8))
            exam_bar.set((ch['exam_percent'] or 0) / 100)
            prac_head = ctk.CTkFrame(bars, fg_color='transparent')
            prac_head.pack(fill='x')
            ctk.CTkLabel(prac_head, text=t('تمرین'), font=font(12), text_color=COLORS['muted']).pack(side='right')
            ctk.CTkLabel(prac_head, text=tn(f'{ch["practice_percent"]}٪'), font=font(12), text_color=COLORS['muted']).pack(side='left')
            prac_bar = ctk.CTkProgressBar(bars, height=9, progress_color=COLORS['accent'])
            prac_bar.pack(fill='x', pady=(2, 4))
            prac_bar.set((ch['practice_percent'] or 0) / 100)
            if ch['top_weak']:
                ctk.CTkLabel(
                    card,
                    text=t('ضعف‌ها: ' + '، '.join(ch['top_weak'])),
                    font=font(13),
                    text_color=COLORS['danger'],
                    wraplength=320,
                    justify='right',
                ).pack(anchor='e', padx=14, pady=2)
            advice = ctk.CTkFrame(card, fg_color=COLORS['bar_bg'], corner_radius=10)
            advice.pack(fill='x', padx=12, pady=(8, 14))
            ctk.CTkLabel(advice, text=t(ch['advice']), font=font(13), text_color=COLORS['text'], wraplength=300, justify='right').pack(anchor='e', padx=10, pady=8)
