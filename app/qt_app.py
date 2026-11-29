import os

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QFontDatabase, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from app.db import Database
from app.helper import ASSETS_DIR, ICON_PATH, answers_match, fa, to_fa_digits
from app.models import Answer, Session, Star, Student
from app.services.diagnostic import Diagnostic
from app.services.mastery import Mastery
from app.services.practice_plan import PracticePlan
from app.services.report import Report


def star_goal(stars):
    for goal in (5, 10, 20, 50, 100):
        if stars < goal:
            return goal
    return ((stars // 50) + 1) * 50


class SidebarButton(QPushButton):
    def __init__(self, text):
        super().__init__(fa(text))
        self.setCursor(Qt.PointingHandCursor)
        self.setCheckable(True)
        self.setMinimumHeight(42)


class HomePage(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(12)

        self.title = QLabel()
        self.title.setObjectName('heroTitle')
        root.addWidget(self.title)

        self.sub = QLabel()
        self.sub.setObjectName('heroSub')
        root.addWidget(self.sub)

        stats = QGridLayout()
        stats.setHorizontalSpacing(10)
        stats.setVerticalSpacing(10)
        root.addLayout(stats)

        self.card_stars = QLabel()
        self.card_weak = QLabel()
        self.card_avg = QLabel()
        for i, (t, c) in enumerate([(fa('ستاره‌ها'), self.card_stars), (fa('مهارت‌های ضعیف'), self.card_weak), (fa('میانگین'), self.card_avg)]):
            box = QFrame()
            box.setObjectName('statCard')
            lay = QVBoxLayout(box)
            lay.setContentsMargins(14, 14, 14, 14)
            l1 = QLabel(t)
            l1.setObjectName('statTitle')
            c.setObjectName('statValue')
            c.setAlignment(Qt.AlignCenter)
            lay.addWidget(l1)
            lay.addWidget(c)
            stats.addWidget(box, 0, i)

        weak_wrap = QFrame()
        weak_wrap.setObjectName('card')
        weak_lay = QVBoxLayout(weak_wrap)
        weak_lay.setContentsMargins(14, 14, 14, 14)
        head = QLabel(fa('نقاط ضعف'))
        head.setObjectName('cardTitle')
        weak_lay.addWidget(head)
        self.weak_list = QListWidget()
        self.weak_list.setObjectName('list')
        weak_lay.addWidget(self.weak_list)
        root.addWidget(weak_wrap, 1)

    def refresh(self):
        sid = self.app.student_id
        student = Student.get(sid)
        name = Student.full_name(student)
        stars = Star.get(sid)
        answers = Answer.by_student(sid)
        skills = Mastery.compute_for_student(sid)
        weak = [s for s in skills if s['label'] == 'ضعیف' and s['attempts'] > 0]
        answered = [s for s in skills if s['attempts'] > 0]
        avg = int(sum(s['percent'] for s in answered) / len(answered)) if answered else 0
        self.title.setText(fa(f'سلام {name}'))
        self.sub.setText(fa(f'تا حالا {to_fa_digits(len(answers))} پاسخ داده‌ای'))
        self.card_stars.setText(fa(to_fa_digits(stars)))
        self.card_weak.setText(fa(to_fa_digits(len(weak))))
        self.card_avg.setText(fa(to_fa_digits(f'{avg}%')))
        self.weak_list.clear()
        if not weak:
            self.weak_list.addItem(QListWidgetItem(fa('فعلاً ضعف مهمی ثبت نشده. یک آزمون بده.')))
            return
        for item in weak[:10]:
            txt = f'{item["skill_title"]} | {item["chapter_title"]} | {to_fa_digits(item["percent"])}٪'
            self.weak_list.addItem(QListWidgetItem(fa(txt)))


class ExamPage(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.questions = []
        self.index = 0
        self.correct = 0
        self.session_id = None
        self.chapter_title = ''

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(10)

        self.head = QLabel(fa('آزمون فصل‌به‌فصل'))
        self.head.setObjectName('cardTitle')
        root.addWidget(self.head)

        self.pick_wrap = QScrollArea()
        self.pick_wrap.setWidgetResizable(True)
        self.pick_body = QWidget()
        self.pick_grid = QGridLayout(self.pick_body)
        self.pick_grid.setSpacing(10)
        self.pick_wrap.setWidget(self.pick_body)
        root.addWidget(self.pick_wrap, 1)

        self.quiz_wrap = QFrame()
        self.quiz_wrap.setObjectName('card')
        quiz = QVBoxLayout(self.quiz_wrap)
        quiz.setContentsMargins(16, 16, 16, 16)
        self.progress = QLabel()
        self.q = QLabel()
        self.q.setWordWrap(True)
        self.q.setObjectName('qText')
        self.feedback = QLabel()
        self.feedback.setWordWrap(True)
        self.answer_input = QLineEdit()
        self.answer_input.setPlaceholderText(fa('پاسخ را بنویس'))
        self.answer_input.returnPressed.connect(self.submit_text)
        self.choice_row = QHBoxLayout()
        self.choice_row.setSpacing(8)
        self.submit_btn = QPushButton(fa('ثبت پاسخ'))
        self.submit_btn.clicked.connect(self.submit_text)
        self.cancel_btn = QPushButton(fa('انصراف و انتخاب فصل'))
        self.cancel_btn.clicked.connect(self.show_picker)
        quiz.addWidget(self.progress)
        quiz.addWidget(self.q)
        quiz.addLayout(self.choice_row)
        quiz.addWidget(self.answer_input)
        quiz.addWidget(self.submit_btn, 0, Qt.AlignRight)
        quiz.addWidget(self.feedback)
        quiz.addWidget(self.cancel_btn, 0, Qt.AlignRight)
        root.addWidget(self.quiz_wrap, 1)
        self.quiz_wrap.hide()

    def on_show(self):
        if self.questions:
            self.show_question()
        else:
            self.show_picker()

    def show_picker(self):
        self.questions = []
        self.index = 0
        self.correct = 0
        self.session_id = None
        self.pick_wrap.show()
        self.quiz_wrap.hide()
        while self.pick_grid.count():
            item = self.pick_grid.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
        chapters = Mastery.curriculum()['chapters']
        progress = Diagnostic.chapter_progress(self.app.student_id)
        for i, ch in enumerate(chapters):
            card = QFrame()
            card.setObjectName('chapterCard')
            lay = QVBoxLayout(card)
            lay.setContentsMargins(12, 12, 12, 12)
            t = QLabel(fa(f'فصل {to_fa_digits(ch["order"])} | {ch["title"]}'))
            m = progress.get(ch['id'])
            if m and m.get('done'):
                d = QLabel(fa(f'شرکت کردی | {to_fa_digits(m["percent"])}٪'))
            else:
                d = QLabel(fa('هنوز شرکت نکردی'))
            b = QPushButton(fa('شروع آزمون'))
            b.clicked.connect(lambda _=False, cid=ch['id'], tt=ch['title']: self.start(cid, tt))
            lay.addWidget(t)
            lay.addWidget(d)
            lay.addWidget(b, 0, Qt.AlignRight)
            self.pick_grid.addWidget(card, i // 3, i % 3)

    def start(self, chapter_id=None, chapter_title='آزمون'):
        if chapter_id:
            qs = Diagnostic.chapter_exam(chapter_id, count=10)
        else:
            qs = Diagnostic.quick_quiz(self.app.student_id, count=12)
        if not qs:
            QMessageBox.warning(self, fa('ریاضی‌یار'), fa('برای این فصل سؤالی پیدا نشد'))
            return
        self.questions = qs
        self.index = 0
        self.correct = 0
        self.chapter_title = chapter_title
        self.session_id = Session.create(self.app.student_id, 'diagnostic', chapter_id)
        self.pick_wrap.hide()
        self.quiz_wrap.show()
        self.show_question()

    def show_question(self):
        total = len(self.questions)
        q = self.questions[self.index]
        self.progress.setText(fa(f'{self.chapter_title} | سؤال {to_fa_digits(self.index + 1)} از {to_fa_digits(total)}'))
        self.q.setText(fa(q['text']))
        self.feedback.setText('')
        self.answer_input.clear()
        while self.choice_row.count():
            item = self.choice_row.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
        if q.get('choices'):
            self.answer_input.hide()
            self.submit_btn.hide()
            for c in q['choices']:
                b = QPushButton(fa(c))
                b.clicked.connect(lambda _=False, v=c: self.submit(v))
                self.choice_row.addWidget(b)
        else:
            self.answer_input.show()
            self.submit_btn.show()

    def submit_text(self):
        self.submit(self.answer_input.text().strip())

    def submit(self, value):
        if not value:
            self.feedback.setText(fa('پاسخ را وارد کن'))
            return
        q = self.questions[self.index]
        ok = answers_match(value, q['answer'])
        Answer.add(self.session_id, self.app.student_id, q, value, ok)
        if ok:
            self.correct += 1
            Star.add(self.app.student_id, 1)
            self.feedback.setText(fa(f'آفرین! {q.get("feedback","")}'))
        else:
            self.feedback.setText(fa(f'پاسخ درست: {q["answer"]} — {q.get("feedback","")}'))
        self.index += 1
        if self.index >= len(self.questions):
            Session.finish(self.session_id)
            total = len(self.questions)
            percent = int(round((self.correct / total) * 100)) if total else 0
            QMessageBox.information(self, fa('نتیجه آزمون'), fa(f'{self.chapter_title}\n{to_fa_digits(self.correct)} از {to_fa_digits(total)} | {to_fa_digits(percent)}٪'))
            self.app.refresh_all()
            self.show_picker()
            return
        self.show_question()


class PracticePage(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.questions = []
        self.index = 0
        self.correct = 0
        self.session_id = None
        self.chapter_title = ''
        self.chapter_id = None
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(10)
        self.title = QLabel(fa('تمرین فصل‌به‌فصل'))
        self.title.setObjectName('cardTitle')
        root.addWidget(self.title)

        self.pick_wrap = QScrollArea()
        self.pick_wrap.setWidgetResizable(True)
        self.pick_body = QWidget()
        self.pick_grid = QGridLayout(self.pick_body)
        self.pick_grid.setSpacing(10)
        self.pick_wrap.setWidget(self.pick_body)
        root.addWidget(self.pick_wrap, 1)

        self.quiz_wrap = QFrame()
        self.quiz_wrap.setObjectName('card')
        qv = QVBoxLayout(self.quiz_wrap)
        qv.setContentsMargins(16, 16, 16, 16)
        self.progress = QLabel()
        self.q = QLabel()
        self.q.setObjectName('qText')
        self.q.setWordWrap(True)
        self.feedback = QLabel()
        self.feedback.setWordWrap(True)
        self.answer_input = QLineEdit()
        self.answer_input.setPlaceholderText(fa('پاسخ را بنویس'))
        self.answer_input.returnPressed.connect(self.submit_text)
        self.choice_row = QHBoxLayout()
        self.submit_btn = QPushButton(fa('ثبت پاسخ'))
        self.submit_btn.clicked.connect(self.submit_text)
        self.cancel_btn = QPushButton(fa('انصراف و انتخاب فصل'))
        self.cancel_btn.clicked.connect(self.show_picker)
        qv.addWidget(self.progress)
        qv.addWidget(self.q)
        qv.addLayout(self.choice_row)
        qv.addWidget(self.answer_input)
        qv.addWidget(self.submit_btn, 0, Qt.AlignRight)
        qv.addWidget(self.feedback)
        qv.addWidget(self.cancel_btn, 0, Qt.AlignRight)
        root.addWidget(self.quiz_wrap, 1)
        self.quiz_wrap.hide()

    def on_show(self):
        if self.questions:
            self.show_question()
        else:
            self.show_picker()

    def show_picker(self):
        self.questions = []
        self.index = 0
        self.correct = 0
        self.session_id = None
        self.pick_wrap.show()
        self.quiz_wrap.hide()
        while self.pick_grid.count():
            item = self.pick_grid.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
        overview = PracticePlan.chapters_overview(self.app.student_id)
        if overview.get('locked'):
            m = QLabel(fa('اول باید آزمون بدهی تا تمرین باز شود'))
            self.pick_grid.addWidget(m, 0, 0)
            return
        chapters = overview.get('chapters', [])
        if not chapters:
            m = QLabel(fa('ضعف ثبت نشده. یک آزمون بده.'))
            self.pick_grid.addWidget(m, 0, 0)
            return
        for i, ch in enumerate(chapters):
            card = QFrame()
            card.setObjectName('chapterCard')
            lay = QVBoxLayout(card)
            lay.setContentsMargins(12, 12, 12, 12)
            t = QLabel(fa(f'فصل {to_fa_digits(ch["order"])} | {ch["title"]}'))
            d = QLabel(fa(f'ضعف آزمون: {to_fa_digits(ch["avg_percent"])}٪ | {to_fa_digits(ch["weak_count"])} مهارت'))
            b = QPushButton(fa('شروع تمرین'))
            b.clicked.connect(lambda _=False, cid=ch['id'], tt=ch['title']: self.start(cid, tt))
            lay.addWidget(t)
            lay.addWidget(d)
            lay.addWidget(b, 0, Qt.AlignRight)
            self.pick_grid.addWidget(card, i // 3, i % 3)

    def start(self, chapter_id, chapter_title):
        pack = PracticePlan.today_pack(self.app.student_id, limit=10, chapter_id=chapter_id)
        if pack.get('locked') or not pack.get('questions'):
            QMessageBox.warning(self, fa('ریاضی‌یار'), fa('برای این فصل تمرین پیدا نشد'))
            return
        self.questions = pack['questions']
        self.index = 0
        self.correct = 0
        self.chapter_id = chapter_id
        self.chapter_title = chapter_title
        self.session_id = Session.create(self.app.student_id, 'practice', chapter_id)
        self.pick_wrap.hide()
        self.quiz_wrap.show()
        self.show_question()

    def show_question(self):
        total = len(self.questions)
        q = self.questions[self.index]
        self.progress.setText(fa(f'{self.chapter_title} | تمرین {to_fa_digits(self.index + 1)} از {to_fa_digits(total)}'))
        self.q.setText(fa(q['text']))
        self.feedback.setText('')
        self.answer_input.clear()
        while self.choice_row.count():
            item = self.choice_row.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()
        if q.get('choices'):
            self.answer_input.hide()
            self.submit_btn.hide()
            for c in q['choices']:
                b = QPushButton(fa(c))
                b.clicked.connect(lambda _=False, v=c: self.submit(v))
                self.choice_row.addWidget(b)
        else:
            self.answer_input.show()
            self.submit_btn.show()

    def submit_text(self):
        self.submit(self.answer_input.text().strip())

    def submit(self, value):
        if not value:
            self.feedback.setText(fa('پاسخ را وارد کن'))
            return
        q = self.questions[self.index]
        ok = answers_match(value, q['answer'])
        Answer.add(self.session_id, self.app.student_id, q, value, ok)
        if ok:
            self.correct += 1
            Star.add(self.app.student_id, 2)
            self.feedback.setText(fa(f'عالی! {q.get("feedback","")}'))
        else:
            self.feedback.setText(fa(f'پاسخ درست: {q["answer"]} — {q.get("feedback","")}'))
        self.index += 1
        if self.index >= len(self.questions):
            Session.finish(self.session_id)
            total = len(self.questions)
            percent, label = PracticePlan.grade(self.correct, total)
            QMessageBox.information(self, fa('نتیجه تمرین'), fa(f'{self.chapter_title}\n{to_fa_digits(percent)}٪ | {label}'))
            self.app.refresh_all()
            self.show_picker()
            return
        self.show_question()


class ReportPage(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(10)
        self.top = QLabel()
        self.top.setObjectName('cardTitle')
        root.addWidget(self.top)
        self.list = QListWidget()
        self.list.setObjectName('list')
        root.addWidget(self.list, 1)

    def refresh(self):
        sid = self.app.student_id
        summary = Report.build_summary(sid)
        self.top.setText(fa(f'گزارش پیشرفت | نمره کلی {to_fa_digits(summary["percent"])}٪ | ستاره {to_fa_digits(summary["stars"])}'))
        self.list.clear()
        cards = Report.build_chapters(sid)
        if not cards:
            self.list.addItem(QListWidgetItem(fa('هنوز آزمون یا تمرینی ثبت نشده.')))
            return
        for ch in cards:
            txt = f'فصل {to_fa_digits(ch["order"])} | {ch["title"]} | تسلط {to_fa_digits(ch["percent"])}٪ | آزمون {to_fa_digits(ch["exam_percent"])}٪ | تمرین {to_fa_digits(ch["practice_percent"])}٪'
            self.list.addItem(QListWidgetItem(fa(txt)))


class AccountPage(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(10)
        title = QLabel(fa('حساب کاربری'))
        title.setObjectName('cardTitle')
        root.addWidget(title)
        card = QFrame()
        card.setObjectName('card')
        lay = QVBoxLayout(card)
        lay.setContentsMargins(14, 14, 14, 14)
        self.first = QLineEdit()
        self.first.setPlaceholderText(fa('نام'))
        self.last = QLineEdit()
        self.last.setPlaceholderText(fa('نام خانوادگی'))
        save = QPushButton(fa('ذخیره'))
        save.clicked.connect(self.save)
        self.msg = QLabel()
        lay.addWidget(self.first)
        lay.addWidget(self.last)
        lay.addWidget(save, 0, Qt.AlignRight)
        lay.addWidget(self.msg)
        root.addWidget(card)
        root.addStretch(1)

    def refresh(self):
        s = Student.get(self.app.student_id)
        self.first.setText(s.get('first_name') or '')
        self.last.setText(s.get('last_name') or '')
        self.msg.setText('')

    def save(self):
        first = self.first.text().strip()
        last = self.last.text().strip()
        if not first or not last:
            self.msg.setText(fa('نام و نام خانوادگی را کامل بنویس'))
            return
        Student.update(self.app.student_id, first, last)
        self.msg.setText(fa('ذخیره شد'))
        self.app.refresh_all()


class RiaziyarQtApp(QMainWindow):
    def __init__(self):
        super().__init__()
        Database.init()
        self.student_id = Student.ensure_owner()
        self.setWindowTitle(fa('ریاضی‌یار ششم'))
        self.resize(1180, 760)
        self.setMinimumSize(1000, 680)
        if os.path.exists(ICON_PATH):
            self.setWindowIcon(QIcon(ICON_PATH))
        self.load_font()
        self.build_ui()
        self.apply_style()
        self.show_page('home')
        self.refresh_all()

    def load_font(self):
        for name in ('Vazirmatn-Regular.ttf', 'Vazirmatn-Bold.ttf', 'Vazirmatn.ttf'):
            p = os.path.join(ASSETS_DIR, 'fonts', name)
            if os.path.exists(p):
                QFontDatabase.addApplicationFont(p)
        QApplication.instance().setFont(QFont('Vazirmatn', 11))

    def build_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        lay = QHBoxLayout(root)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        side = QFrame()
        side.setObjectName('sidebar')
        side.setFixedWidth(232)
        s = QVBoxLayout(side)
        s.setContentsMargins(16, 20, 16, 16)
        s.setSpacing(8)
        logo = QLabel(fa('ریاضی‌یار'))
        logo.setObjectName('logo')
        who = Student.full_name(Student.get(self.student_id))
        self.who = QLabel(fa(who))
        self.who.setObjectName('who')
        s.addWidget(logo)
        s.addWidget(self.who)

        self.buttons = {}
        for key, text in [('home', 'خانه'), ('exam', 'آزمون'), ('practice', 'تمرین'), ('report', 'گزارش'), ('account', 'حساب')]:
            b = SidebarButton(text)
            b.clicked.connect(lambda _=False, k=key: self.show_page(k))
            s.addWidget(b)
            self.buttons[key] = b
        s.addStretch(1)
        cred = QLabel(fa('سازنده نیما اورنگی\nشهید نیک‌نژاد · ناحیه ۴ کرج'))
        cred.setObjectName('credit')
        s.addWidget(cred)
        lay.addWidget(side)

        self.stack = QStackedWidget()
        wrap = QFrame()
        wrap.setObjectName('main')
        wlay = QVBoxLayout(wrap)
        wlay.setContentsMargins(0, 0, 0, 0)
        wlay.addWidget(self.stack)
        lay.addWidget(wrap, 1)

        self.pages = {
            'home': HomePage(self),
            'exam': ExamPage(self),
            'practice': PracticePage(self),
            'report': ReportPage(self),
            'account': AccountPage(self),
        }
        for p in self.pages.values():
            self.stack.addWidget(p)

    def show_page(self, key):
        for k, b in self.buttons.items():
            b.setChecked(k == key)
        page = self.pages[key]
        self.stack.setCurrentWidget(page)
        if hasattr(page, 'on_show'):
            page.on_show()
        if hasattr(page, 'refresh'):
            page.refresh()

    def refresh_all(self):
        who = Student.full_name(Student.get(self.student_id))
        self.who.setText(fa(who))
        for k in ('home', 'report', 'account'):
            p = self.pages[k]
            if hasattr(p, 'refresh'):
                p.refresh()

    def apply_style(self):
        self.setLayoutDirection(Qt.RightToLeft)
        self.setStyleSheet(
            """
            QMainWindow { background:#e8f6f8; }
            #sidebar { background:#0e8a8a; }
            #logo { color:white; font-size:34px; font-weight:700; }
            #who { color:#d7fffb; font-size:14px; margin-bottom:10px; }
            SidebarButton {
                background:transparent; color:white; border:none; border-radius:10px;
                font-size:17px; text-align:center; padding:10px;
            }
            SidebarButton:hover, SidebarButton:checked { background:#0a6b6b; }
            #credit { color:#b7e8e4; font-size:12px; }
            #main { background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #e8f6f8, stop:0.55 #d7f0f2, stop:1 #fff8f0); }
            #card, #statCard, #chapterCard {
                background:white; border:1px solid #d5ecee; border-radius:16px;
            }
            #cardTitle { color:#1d3557; font-size:24px; font-weight:700; }
            #heroTitle { color:#0e8a8a; font-size:32px; font-weight:700; }
            #heroSub { color:#5c6b7a; font-size:16px; }
            #statTitle { color:#5c6b7a; font-size:14px; }
            #statValue { color:#0e8a8a; font-size:30px; font-weight:700; }
            #qText { font-size:28px; color:#1d3557; font-weight:700; }
            #list {
                border:1px solid #d5ecee; border-radius:10px; background:white; padding:6px;
            }
            QListWidget::item { padding:8px; border-bottom:1px solid #edf6f7; }
            QPushButton {
                background:#0e8a8a; color:white; border:none; border-radius:10px;
                padding:10px 14px; font-size:15px;
            }
            QPushButton:hover { background:#0a6b6b; }
            QLineEdit {
                background:white; border:1px solid #cfe6e8; border-radius:10px; padding:10px; font-size:16px;
            }
            QLabel { color:#1d3557; }
            """
        )
