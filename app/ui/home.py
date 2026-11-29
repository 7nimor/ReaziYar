import customtkinter as ctk

from app.models import Student, Star, Answer
from app.services.mastery import Mastery
from app.services.practice_plan import PracticePlan
from app.ui.stickers import sticker_image
from app.ui.theme import COLORS, font, t, tn, label_color


CHEERS = [
    ('rocket.png', 'امروز روز پیشرفته', 'یه فصل رو شروع کن و ستاره جمع کن'),
    ('target.png', 'مغزت داره قوی‌تر میشه', 'هر تمرین درست یعنی یه قدم جلوتر'),
    ('star.png', 'ستاره بعدی منتظرته', 'با آزمون فصل، مسیرت روشن‌تر میشه'),
    ('trophy.png', 'تو می‌تونی قهرمان باشی', 'ضعف‌ها فقط تمرین بیشتر می‌خوان'),
]


def star_goal(stars):
    for goal in (5, 10, 20, 50, 100):
        if stars < goal:
            return goal
    return ((stars // 50) + 1) * 50


class HomeView(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color='transparent')
        self.app = app
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(5, weight=1)

        self.cheer = ctk.CTkFrame(self, fg_color=COLORS['card'], corner_radius=18)
        self.cheer.grid(row=0, column=0, sticky='ew', padx=28, pady=(24, 8))
        self.cheer_title = ctk.CTkLabel(self.cheer, text='', font=font(20, 'bold'), text_color=COLORS['primary'])
        self.cheer_title.pack(anchor='e', padx=18, pady=(16, 4))
        self.cheer_text = ctk.CTkLabel(self.cheer, text='', font=font(14), text_color=COLORS['muted'])
        self.cheer_text.pack(anchor='e', padx=18, pady=(0, 16))

        self.hero = ctk.CTkFrame(self, fg_color=COLORS['card'], corner_radius=20)
        self.hero.grid(row=1, column=0, sticky='ew', padx=28, pady=8)
        self.title_label = ctk.CTkLabel(self.hero, text=t('سلام'), font=font(34, 'bold'), text_color=COLORS['primary'])
        self.title_label.pack(pady=(22, 6), padx=20, anchor='e')
        self.sub_label = ctk.CTkLabel(self.hero, text='', font=font(17), text_color=COLORS['text'])
        self.sub_label.pack(pady=(0, 10), padx=20, anchor='e')

        self.path = ctk.CTkFrame(self.hero, fg_color='transparent')
        self.path.pack(fill='x', padx=14, pady=(0, 12))
        for i in range(3):
            self.path.grid_columnconfigure(i, weight=1)
        self.path_cards = []
        self._path_icons = []
        for i, (num, title, text, ico) in enumerate([
            ('مرحله ۱', 'آزمون', 'یک فصل را امتحان کن تا بفهمیم کجا قوی هستی', 'books.png'),
            ('مرحله ۲', 'تمرین', 'ضعف‌های همان آزمون را با تمرین قوی کن', 'target.png'),
            ('مرحله ۳', 'گزارش', 'پیشرفت و ستاره‌هایت را ببین', 'trophy.png'),
        ]):
            card = ctk.CTkFrame(self.path, fg_color=COLORS['bar_bg'], corner_radius=14, border_width=1, border_color='#d5ecee')
            card.grid(row=0, column=i, sticky='nsew', padx=6, pady=4)
            img = sticker_image(ico, 28)
            if img is not None:
                self._path_icons.append(img)
                ctk.CTkLabel(card, text='', image=img).pack(anchor='w', padx=12, pady=(10, 0))
            ctk.CTkLabel(card, text=t(num), font=font(12), text_color=COLORS['primary']).pack(anchor='e', padx=12, pady=(2, 0))
            ctk.CTkLabel(card, text=t(title), font=font(15, 'bold'), text_color=COLORS['text']).pack(anchor='e', padx=12, pady=2)
            ctk.CTkLabel(card, text=t(text), font=font(12), text_color=COLORS['muted'], wraplength=200, justify='right').pack(anchor='e', padx=12, pady=(0, 12))
            self.path_cards.append(card)

        actions = ctk.CTkFrame(self.hero, fg_color='transparent')
        actions.pack(pady=(0, 22))
        ctk.CTkButton(
            actions, text=t('شروع آزمون'), font=font(18, 'bold'), width=160, height=48,
            fg_color=COLORS['primary'], hover_color=COLORS['primary_dark'],
            command=self.go_exam,
        ).pack(side='right', padx=8)
        ctk.CTkButton(
            actions, text=t('تمرین'), font=font(16), width=150, height=48,
            fg_color=COLORS['accent2'], hover_color=COLORS['primary'],
            command=lambda: app.show('PracticeView'),
        ).pack(side='right', padx=8)
        ctk.CTkButton(
            actions, text=t('گزارش'), font=font(16), width=120, height=48,
            fg_color=COLORS['accent'], hover_color='#E08E3D', text_color=COLORS['text'],
            command=lambda: app.show('ReportView'),
        ).pack(side='right', padx=8)

        self.cheer_grid = ctk.CTkFrame(self, fg_color='transparent')
        self.cheer_grid.grid(row=2, column=0, sticky='ew', padx=20, pady=4)
        for i in range(4):
            self.cheer_grid.grid_columnconfigure(i, weight=1)
        self._cheer_icons = []
        for i, (ico, title, text) in enumerate(CHEERS):
            card = ctk.CTkFrame(self.cheer_grid, fg_color=COLORS['card'], corner_radius=14)
            card.grid(row=0, column=i, sticky='ew', padx=8, pady=8)
            img = sticker_image(ico, 34)
            if img is not None:
                self._cheer_icons.append(img)
                ctk.CTkLabel(card, text='', image=img).pack(pady=(12, 2))
            ctk.CTkLabel(card, text=t(title), font=font(14, 'bold'), text_color=COLORS['text']).pack(pady=2)
            ctk.CTkLabel(card, text=t(text), font=font(12), text_color=COLORS['muted'], wraplength=180, justify='center').pack(padx=10, pady=(2, 12))

        self.stats = ctk.CTkFrame(self, fg_color='transparent')
        self.stats.grid(row=3, column=0, sticky='ew', padx=28, pady=4)
        for i in range(3):
            self.stats.grid_columnconfigure(i, weight=1)
        self.cards = []
        star_card = ctk.CTkFrame(self.stats, fg_color=COLORS['card'], corner_radius=16)
        star_card.grid(row=0, column=0, sticky='ew', padx=8, pady=8)
        ctk.CTkLabel(star_card, text=t('ستاره‌ها'), font=font(15), text_color=COLORS['muted']).pack(pady=(16, 4))
        star_value = ctk.CTkLabel(star_card, text=t('—'), font=font(30, 'bold'), text_color=COLORS['primary'])
        star_value.pack(pady=(0, 4))
        self.star_goal_label = ctk.CTkLabel(star_card, text='', font=font(12), text_color=COLORS['muted'])
        self.star_goal_label.pack(anchor='e', padx=16, pady=(0, 4))
        self.star_bar = ctk.CTkProgressBar(star_card, height=10, progress_color=COLORS['primary'])
        self.star_bar.pack(fill='x', padx=16, pady=(0, 14))
        self.star_bar.set(0)
        self.cards.append(star_value)
        for i, title in enumerate(['مهارت‌های ضعیف', 'میانگین'], start=1):
            card = ctk.CTkFrame(self.stats, fg_color=COLORS['card'], corner_radius=16, height=110)
            card.grid(row=0, column=i, sticky='ew', padx=8, pady=8)
            ctk.CTkLabel(card, text=t(title), font=font(15), text_color=COLORS['muted']).pack(pady=(16, 4))
            value = ctk.CTkLabel(card, text=t('—'), font=font(30, 'bold'), text_color=COLORS['primary'])
            value.pack(pady=(0, 14))
            self.cards.append(value)

        guide = ctk.CTkFrame(self, fg_color=COLORS['card'], corner_radius=16)
        guide.grid(row=4, column=0, sticky='ew', padx=28, pady=8)
        ctk.CTkLabel(guide, text=t('راهنما'), font=font(20, 'bold'), text_color=COLORS['text']).pack(anchor='e', padx=16, pady=(14, 4))
        ctk.CTkLabel(
            guide,
            text=t('چطور ستاره بگیری و با آزمون و تمرین جلو بروی'),
            font=font(14),
            text_color=COLORS['muted'],
        ).pack(anchor='e', padx=16, pady=(0, 8))
        for title, text in [
            (
                'آزمون',
                'از منوی آزمون یک فصل را انتخاب کن. سؤال‌ها را جواب بده. هر پاسخ درست، یک ستاره می‌دهد. اول آزمون بده تا بفهمیم کجا قوی و کجا ضعیف هستی.',
            ),
            (
                'تمرین',
                'بعد از آزمون، تمرین همان فصل‌هایی که ضعیف بودی باز می‌شود. هر پاسخ درست در تمرین، دو ستاره می‌دهد. تمرین برای قوی‌تر شدن ضعف‌هاست.',
            ),
            (
                'ستاره‌ها و گزارش',
                'ستاره‌ها با جواب درست جمع می‌شوند. در گزارش فقط فصل‌هایی را می‌بینی که آزمون یا تمرین داده‌ای؛ آنجا می‌فهمی چند بار شرکت کردی و نمره‌ات چند بوده.',
            ),
        ]:
            box = ctk.CTkFrame(guide, fg_color=COLORS['bar_bg'], corner_radius=10)
            box.pack(fill='x', padx=14, pady=6)
            ctk.CTkLabel(box, text=t(title), font=font(15, 'bold'), text_color=COLORS['primary']).pack(anchor='e', padx=12, pady=(10, 2))
            ctk.CTkLabel(
                box,
                text=t(text),
                font=font(13),
                text_color=COLORS['text'],
                wraplength=720,
                justify='right',
            ).pack(anchor='e', padx=12, pady=(0, 10))
        ctk.CTkLabel(guide, text='', height=6).pack()

        self.weak_box = ctk.CTkScrollableFrame(self, fg_color=COLORS['card'], corner_radius=16, height=180)
        self.weak_box.grid(row=5, column=0, sticky='nsew', padx=28, pady=12)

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
        weak = [s for s in skills if s['label'] == 'ضعیف' and s['attempts'] > 0]
        answered = [s for s in skills if s['attempts'] > 0]
        if answered:
            avg = int(sum(s['percent'] for s in answered) / len(answered))
        else:
            avg = 0
        goal = star_goal(stars)
        goal_pct = min(1.0, stars / goal) if goal else 0
        has_exam = PracticePlan.has_exam(sid)

        if stars >= 20:
            self.cheer_title.configure(text=t(f'وای {name}، ستاره‌هات زیاد شدن!'))
            self.cheer_text.configure(text=t('داری قهرمان ریاضی میشی؛ یه فصل دیگه رو هم بترکون'))
        elif stars >= 5:
            self.cheer_title.configure(text=t(f'سلام {name}'))
            self.cheer_text.configure(text=t(f'تا حالا {tn(stars)} ستاره گرفتی؛ امروز هم یکی دیگه جمع کن'))
        else:
            self.cheer_title.configure(text=t(f'سلام {name}'))
            self.cheer_text.configure(text=t('اولین ستاره‌هات منتظرن؛ یه آزمون کوتاه شروع کن'))

        self.title_label.configure(text=t(f'سلام {name}'))
        self.sub_label.configure(text=t(f'تا حالا {tn(len(answers))} پاسخ داده‌ای'))
        self.cards[0].configure(text=tn(stars))
        self.cards[1].configure(text=tn(len(weak)))
        self.cards[2].configure(text=tn(f'{avg}%'))
        self.star_goal_label.configure(text=t(f'{tn(stars)} از {tn(goal)} تا ستاره بعدی'))
        self.star_bar.set(goal_pct)

        self.path_cards[0].configure(border_color=COLORS['primary'], fg_color='#eefaf8')
        self.path_cards[1].configure(
            border_color=COLORS['primary'] if has_exam else '#d5ecee',
            fg_color='#eefaf8' if has_exam else COLORS['bar_bg'],
        )
        self.path_cards[2].configure(
            border_color=COLORS['primary'] if answers else '#d5ecee',
            fg_color='#eefaf8' if answers else COLORS['bar_bg'],
        )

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
