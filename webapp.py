import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from flask import Flask, redirect, render_template_string, request, session, url_for

from app.db import Database
from app.helper import answers_match, to_fa_digits
from app.models import Answer, Session, Star, Student
from app.services.diagnostic import Diagnostic
from app.services.mastery import Mastery
from app.services.practice_plan import PracticePlan
from app.services.report import Report

Database.init()

app = Flask(__name__)
app.secret_key = 'riaziyar-local-v2'

BASE = """
<!doctype html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ریاضی‌یار ششم</title>
<style>
@import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;700&display=swap');
:root {
  --bg:#E8F6F8; --card:#fff; --primary:#0E8A8A; --primary-dark:#0A6B6B;
  --accent:#F4A261; --accent2:#2A9D8F; --text:#1D3557; --muted:#5C6B7A;
  --weak:#E76F51; --mid:#E9C46A; --strong:#2A9D8F; --bar:#D7EEF0;
}
* { box-sizing:border-box; }
body { margin:0; font-family:'Vazirmatn', Tahoma, sans-serif; background:var(--bg); color:var(--text); }
.layout { display:flex; min-height:100vh; }
.side { width:220px; background:var(--primary); color:#fff; padding:24px 16px; display:flex; flex-direction:column; }
.side h1 { margin:0 0 6px; font-size:28px; text-align:center; }
.side .who { text-align:center; color:#D7FFFB; margin-bottom:24px; font-size:14px; }
.side a { color:#fff; text-decoration:none; display:block; padding:12px; border-radius:10px; margin:4px 0; text-align:center; }
.side a:hover, .side a.active { background:var(--primary-dark); }
.side .credit { margin-top:auto; text-align:center; color:#B7E8E4; font-size:13px; }
.main { flex:1; padding:28px; position:relative; overflow:hidden; }
.card { background:var(--card); border-radius:18px; padding:20px; margin-bottom:16px; }
h2 { margin:0 0 8px; color:var(--text); }
.muted { color:var(--muted); }
.btn { border:0; border-radius:12px; padding:12px 18px; font-family:inherit; font-size:16px; cursor:pointer; text-decoration:none; display:inline-block; }
.btn-primary { background:var(--primary); color:#fff; font-weight:700; }
.btn-accent { background:var(--accent2); color:#fff; }
.btn-soft { background:var(--accent); color:var(--text); }
.actions { display:flex; gap:10px; flex-wrap:wrap; margin-top:16px; }
.stats { display:grid; grid-template-columns:repeat(3,1fr); gap:12px; }
.stat { background:var(--card); border-radius:16px; padding:18px; text-align:center; }
.stat .v { font-size:30px; font-weight:700; color:var(--primary); margin-top:8px; }
.row { background:var(--bar); border-radius:12px; padding:12px 14px; margin:8px 0; }
.weak { color:var(--weak); } .mid { color:var(--mid); } .strong { color:var(--strong); }
input, select { font-family:inherit; font-size:16px; padding:10px 12px; border:1px solid #cfe6e8; border-radius:10px; }
.q { font-size:24px; font-weight:700; margin:18px 0; line-height:1.7; }
.feedback { margin-top:12px; font-size:16px; }
.ok { color:var(--strong); } .bad { color:var(--weak); }
form.inline { display:flex; gap:10px; flex-wrap:wrap; align-items:center; }
.chapters { display:grid; grid-template-columns:repeat(auto-fill,minmax(220px,1fr)); gap:14px; margin-top:16px; }
.chapter-card { background:linear-gradient(180deg,#fff 0%,#f3fbfc 100%); border:1px solid #d5ecee; border-radius:18px; padding:18px; text-align:right; transition:.15s; }
.chapter-card:hover { transform:translateY(-2px); border-color:var(--primary); box-shadow:0 8px 20px rgba(14,138,138,.12); }
.chapter-card .num { display:inline-block; background:var(--bar); color:var(--primary); border-radius:999px; padding:4px 10px; font-size:13px; margin-bottom:8px; }
.chapter-card h3 { margin:0 0 8px; font-size:18px; }
.chapter-card p { margin:0 0 10px; color:var(--muted); font-size:14px; }
.chapter-card .status { margin:0 0 12px; font-size:13px; font-weight:700; }
.chapter-card .status.done { color:var(--strong); }
.chapter-card .status.todo { color:var(--accent); }
.chapter-card.done-card { border-color:#9fd6cf; background:linear-gradient(180deg,#fff 0%,#eefaf8 100%); }
.progress-wrap { background:#dceff1; border-radius:999px; height:12px; overflow:hidden; margin:12px 0 4px; }
.progress-bar { height:100%; background:linear-gradient(90deg,var(--accent2),var(--primary)); width:0; }
.meta { display:flex; justify-content:space-between; gap:10px; color:var(--muted); font-size:14px; margin-bottom:8px; }
.badge { display:inline-block; background:var(--bar); color:var(--primary-dark); border-radius:999px; padding:4px 10px; font-size:13px; margin-left:6px; }
.choices { display:flex; flex-wrap:wrap; gap:10px; margin:12px 0; }
.choice-btn { background:#fff; border:2px solid #cfe6e8; border-radius:12px; padding:12px 18px; font-family:inherit; font-size:16px; cursor:pointer; min-width:90px; }
.choice-btn:hover { border-color:var(--primary); background:#f0fafb; }
.exam-box { background:var(--card); border-radius:22px; padding:28px; box-shadow:0 10px 28px rgba(29,53,87,.06); }
.result-score { font-size:42px; font-weight:700; color:var(--primary); margin:10px 0; }
.report-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(260px,1fr)); gap:16px; margin-top:16px; }
.report-card { background:var(--card); border-radius:18px; padding:18px; border:1px solid #d5ecee; animation:rise .55s ease both; }
.report-card h3 { margin:0 0 8px; font-size:18px; }
.report-card .hint { color:var(--muted); font-size:13px; margin:0 0 10px; line-height:1.7; }
.report-card .advice { background:var(--bar); border-radius:12px; padding:10px 12px; font-size:14px; margin:10px 0; line-height:1.7; }
.report-card .meta-line { font-size:13px; margin:4px 0; color:var(--text); }
.report-grid .report-card:nth-child(1) { animation-delay:.05s; }
.report-grid .report-card:nth-child(2) { animation-delay:.1s; }
.report-grid .report-card:nth-child(3) { animation-delay:.15s; }
.report-grid .report-card:nth-child(4) { animation-delay:.2s; }
.report-grid .report-card:nth-child(5) { animation-delay:.25s; }
.report-grid .report-card:nth-child(6) { animation-delay:.3s; }
.report-grid .report-card:nth-child(7) { animation-delay:.35s; }
@keyframes rise { from { opacity:0; transform:translateY(18px) scale(.98); } to { opacity:1; transform:none; } }
@keyframes floaty { 0%,100% { transform:translateY(0) rotate(-4deg); } 50% { transform:translateY(-10px) rotate(4deg); } }
@keyframes bob { 0%,100% { transform:translateY(0); } 50% { transform:translateY(-6px); } }
@keyframes pop { 0% { transform:scale(.6); opacity:0; } 70% { transform:scale(1.08); } 100% { transform:scale(1); opacity:1; } }
@keyframes wiggle { 0%,100% { transform:rotate(-6deg); } 50% { transform:rotate(6deg); } }
@keyframes spark { 0%,100% { transform:scale(1); } 50% { transform:scale(1.18); } }
@keyframes slidein { from { opacity:0; transform:translateX(24px); } to { opacity:1; transform:none; } }
@keyframes fillbar { from { width:0; } }
@keyframes clap { 0%,100% { transform:scale(1) rotate(0); } 40% { transform:scale(1.2) rotate(-8deg); } 70% { transform:scale(1.1) rotate(8deg); } }
.stickers { pointer-events:none; position:absolute; inset:0; z-index:0; overflow:hidden; }
.stickers .sticker { position:absolute; font-size:28px; opacity:.55; animation:floaty 4.5s ease-in-out infinite; filter:drop-shadow(0 4px 6px rgba(29,53,87,.12)); }
.stickers .s1 { top:8%; left:6%; animation-delay:0s; }
.stickers .s2 { top:18%; left:78%; animation:bob 3.2s ease-in-out infinite; font-size:34px; }
.stickers .s3 { top:62%; left:88%; animation:wiggle 3.8s ease-in-out infinite; font-size:30px; }
.stickers .s4 { top:78%; left:10%; animation:floaty 5.2s ease-in-out infinite .6s; font-size:26px; }
.stickers .s5 { top:40%; left:4%; animation:spark 2.8s ease-in-out infinite; font-size:22px; opacity:.4; }
.stickers .s6 { top:88%; left:55%; animation:bob 4s ease-in-out infinite .4s; font-size:24px; opacity:.45; }
.main > *:not(.stickers) { position:relative; z-index:1; }
.card, .exam-box, .stat, .chapter-card { animation:rise .5s ease both; }
.stats .stat:nth-child(1) { animation-delay:.05s; }
.stats .stat:nth-child(2) { animation-delay:.12s; }
.stats .stat:nth-child(3) { animation-delay:.2s; }
.chapters .chapter-card:nth-child(1) { animation-delay:.04s; }
.chapters .chapter-card:nth-child(2) { animation-delay:.08s; }
.chapters .chapter-card:nth-child(3) { animation-delay:.12s; }
.chapters .chapter-card:nth-child(4) { animation-delay:.16s; }
.chapters .chapter-card:nth-child(5) { animation-delay:.2s; }
.chapters .chapter-card:nth-child(6) { animation-delay:.24s; }
.chapters .chapter-card:nth-child(7) { animation-delay:.28s; }
.chapter-card:hover { transform:translateY(-6px) scale(1.01); }
.btn { transition:transform .18s ease, box-shadow .18s ease, background .18s ease; }
.btn:hover { transform:translateY(-2px) scale(1.03); box-shadow:0 8px 18px rgba(14,138,138,.22); }
.btn:active { transform:scale(.97); }
.choice-btn { transition:transform .15s ease, border-color .15s ease, background .15s ease; }
.choice-btn:hover { transform:translateY(-2px) scale(1.04); }
.side a { transition:background .2s ease, transform .15s ease; }
.side a:hover { transform:translateX(-3px); }
.side h1 { animation:bob 3.5s ease-in-out infinite; }
.cheer { display:flex; align-items:center; gap:14px; background:linear-gradient(120deg,#fff 0%,#e8faf6 45%,#fff4e8 100%); border:1px solid #cfe8e4; border-radius:18px; padding:16px 18px; margin-bottom:16px; animation:slidein .55s ease both; box-shadow:0 8px 22px rgba(42,157,143,.08); }
.cheer .emoji { font-size:40px; animation:clap 2.4s ease-in-out infinite; flex-shrink:0; }
.cheer .text { flex:1; }
.cheer .text strong { display:block; font-size:17px; margin-bottom:4px; }
.cheer .text span { color:var(--muted); font-size:14px; line-height:1.7; }
.cheer-grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(200px,1fr)); gap:12px; margin:16px 0; }
.cheer-mini { background:var(--card); border-radius:16px; padding:14px; text-align:center; border:1px solid #d5ecee; animation:rise .5s ease both; transition:transform .2s ease; }
.cheer-mini:hover { transform:translateY(-4px) rotate(-1deg); }
.cheer-mini .e { font-size:32px; display:block; margin-bottom:6px; animation:floaty 3.6s ease-in-out infinite; }
.cheer-mini .t { font-size:14px; font-weight:700; }
.cheer-mini .d { font-size:12px; color:var(--muted); margin-top:4px; line-height:1.6; }
.cheer-mini:nth-child(2) .e { animation-delay:.4s; }
.cheer-mini:nth-child(3) .e { animation-delay:.8s; }
.cheer-mini:nth-child(4) .e { animation-delay:1.2s; }
.result-wrap { text-align:center; }
.result-sticker { font-size:64px; display:inline-block; animation:pop .55s cubic-bezier(.2,1.4,.4,1) both, bob 2.8s ease-in-out infinite .55s; margin-bottom:6px; }
.result-score { animation:pop .6s ease both .1s; }
.progress-bar { transition:width .7s ease; animation:fillbar .9s ease both; }
.feedback .ok, .feedback .bad { animation:pop .35s ease both; display:inline-block; }
.badge { animation:rise .4s ease both; }
.stat .v { animation:spark 2.6s ease-in-out infinite; display:inline-block; }
.hero-stick { display:inline-block; font-size:28px; vertical-align:middle; margin-left:8px; animation:wiggle 2.8s ease-in-out infinite; }
@media (prefers-reduced-motion:reduce) {
  *, .stickers .sticker, .side h1, .cheer .emoji, .cheer-mini .e, .result-sticker, .stat .v, .hero-stick {
    animation:none !important; transition:none !important;
  }
}
</style>
</head>
<body>
<div class="layout">
  <aside class="side">
    <h1>ریاضی‌یار</h1>
    <div class="who">{{ who }}</div>
    <a href="{{ url_for('home') }}" class="{{ 'active' if tab=='home' else '' }}">خانه</a>
    <a href="{{ url_for('exam') }}" class="{{ 'active' if tab=='exam' else '' }}">آزمون</a>
    <a href="{{ url_for('practice') }}" class="{{ 'active' if tab=='practice' else '' }}">تمرین</a>
    <a href="{{ url_for('report') }}" class="{{ 'active' if tab=='report' else '' }}">گزارش</a>
    <a href="{{ url_for('account') }}" class="{{ 'active' if tab=='account' else '' }}">حساب</a>
    <div class="credit">معلم: نیما اورنگی<br>شهید نیک‌نژاد · ناحیه ۴ کرج</div>
  </aside>
  <main class="main">
    <div class="stickers" aria-hidden="true">
      <span class="sticker s1">⭐</span>
      <span class="sticker s2">🚀</span>
      <span class="sticker s3">🏆</span>
      <span class="sticker s4">🎯</span>
      <span class="sticker s5">✨</span>
      <span class="sticker s6">📚</span>
    </div>
    {{ body|safe }}
  </main>
</div>
</body>
</html>
"""

CHEERS = [
    ('🔥', 'امروز روز پیشرفته', 'یه فصل رو شروع کن و ستاره جمع کن'),
    ('💪', 'مغزت داره قوی‌تر میشه', 'هر تمرین درست یعنی یه قدم جلوتر'),
    ('🌟', 'ستاره بعدی منتظرته', 'با آزمون فصل، مسیرت روشن‌تر میشه'),
    ('🎉', 'تو می‌تونی قهرمان باشی', 'ضعف‌ها فقط تمرین بیشتر می‌خوان'),
    ('🧠', 'ریاضی مثل بازیه', 'هر سؤال یه مرحله جدیده'),
    ('🚀', 'پرواز کن به فصل بعدی', 'تمرکز کوتاه بهتر از عجله‌ست'),
]

RESULT_STICKERS = [
    (90, '🏆', 'عالی بودی!', 'نمره‌ات فوق‌العاده‌ست؛ همین‌طور ادامه بده'),
    (70, '🌟', 'آفرین قهرمان!', 'داری عالی پیش میری؛ یک دور دیگه تمرین کن'),
    (40, '💪', 'رو به جلویی!', 'یه کم دیگه تمرین کن تا بترکی'),
    (0, '🌱', 'شروع خوبیه', 'هر اشتباه یعنی یه چیز تازه یاد گرفتی'),
]


def owner_id():
    return Student.ensure_owner()


def who_name():
    s = Student.get(owner_id())
    return Student.full_name(s) if s else ''


def page(tab, body):
    return render_template_string(BASE, tab=tab, body=body, who=who_name())


def label_class(label):
    if label == 'ضعیف':
        return 'weak'
    if label == 'متوسط':
        return 'mid'
    return 'strong'


def cheer_box(emoji, title, text):
    return (
        f'<div class="cheer"><div class="emoji">{emoji}</div>'
        f'<div class="text"><strong>{title}</strong><span>{text}</span></div></div>'
    )


def cheer_grid(items=None):
    items = items or CHEERS[:4]
    bits = []
    for i, (emoji, title, text) in enumerate(items):
        bits.append(
            f'<div class="cheer-mini" style="animation-delay:{.05 + i * .07:.2f}s">'
            f'<span class="e">{emoji}</span><div class="t">{title}</div>'
            f'<div class="d">{text}</div></div>'
        )
    return f'<div class="cheer-grid">{"".join(bits)}</div>'


def result_cheer(percent):
    for min_p, emoji, title, text in RESULT_STICKERS:
        if percent >= min_p:
            return (
                f'<div class="result-wrap"><div class="result-sticker">{emoji}</div></div>'
                f'{cheer_box(emoji, title, text)}'
            )
    return cheer_box('🌱', 'شروع خوبیه', 'هر اشتباه یعنی یه چیز تازه یاد گرفتی')


@app.route('/')
def home():
    sid = owner_id()
    student = Student.get(sid)
    stars = Star.get(sid)
    answers = Answer.by_student(sid)
    skills = Mastery.compute_for_student(sid)
    weak = [s for s in skills if s['label'] == 'ضعیف']
    chapters = Mastery.chapter_summary(sid)
    avg = int(sum(c['percent'] for c in chapters) / len(chapters)) if chapters else 0
    weak_html = ''
    if not weak:
        weak_html = '<div class="muted">فعلاً ضعف مهمی ثبت نشده. یک آزمون بده.</div>'
    else:
        for item in weak[:8]:
            weak_html += f'<div class="row {label_class(item["label"])}">{item["skill_title"]} | {item["chapter_title"]} | {to_fa_digits(item["percent"])}٪ | تمرین پیشنهادی {to_fa_digits(item["needed_practice"])}</div>'
    if stars >= 20:
        top = cheer_box('🏆', f'وای {Student.full_name(student)}، ستاره‌هات زیاد شدن!', 'داری قهرمان ریاضی میشی؛ یه فصل دیگه رو هم بترکون')
    elif stars >= 5:
        top = cheer_box('⭐', f'سلام {Student.full_name(student)}', f'تا حالا {to_fa_digits(stars)} ستاره گرفتی؛ امروز هم یکی دیگه جمع کن')
    else:
        top = cheer_box('🚀', f'سلام {Student.full_name(student)}', 'اولین ستاره‌هات منتظرن؛ یه آزمون کوتاه شروع کن')
    body = f'''
    {top}
    <div class="card">
      <h2>سلام {Student.full_name(student)} <span class="hero-stick">✨</span></h2>
      <div class="muted">تا حالا {to_fa_digits(len(answers))} پاسخ داده‌ای</div>
      <div class="actions">
        <a class="btn btn-primary" href="{url_for('exam')}">شروع آزمون</a>
        <a class="btn btn-accent" href="{url_for('practice')}">تمرین</a>
        <a class="btn btn-soft" href="{url_for('report')}">گزارش</a>
      </div>
    </div>
    {cheer_grid()}
    <div class="stats">
      <div class="stat"><div class="muted">ستاره‌ها</div><div class="v">{to_fa_digits(stars)}</div></div>
      <div class="stat"><div class="muted">مهارت‌های ضعیف</div><div class="v">{to_fa_digits(len(weak))}</div></div>
      <div class="stat"><div class="muted">میانگین</div><div class="v">{to_fa_digits(avg)}%</div></div>
    </div>
    <div class="card" style="margin-top:16px"><h2>نقاط ضعف</h2>{weak_html}</div>
    '''
    return page('home', body)


@app.route('/account', methods=['GET', 'POST'])
def account():
    sid = owner_id()
    student = Student.get(sid)
    msg = ''
    if request.method == 'POST':
        first = request.form.get('first_name', '').strip()
        last = request.form.get('last_name', '').strip()
        if first and last:
            Student.update(sid, first, last)
            msg = '<div class="ok feedback">حساب ذخیره شد</div>'
            student = Student.get(sid)
        else:
            msg = '<div class="bad feedback">نام و نام خانوادگی را کامل بنویس</div>'
    body = f'''
    <div class="card">
      <h2>حساب کاربری</h2>
      <div class="muted">این برنامه فقط یک کاربر دارد</div>
      <form method="post" class="inline" style="margin-top:16px">
        <input name="first_name" value="{student['first_name']}" placeholder="نام">
        <input name="last_name" value="{student['last_name']}" placeholder="نام خانوادگی">
        <button class="btn btn-primary" type="submit">ذخیره</button>
      </form>
      {msg}
    </div>
    '''
    return page('account', body)


@app.route('/exam')
def exam():
    result = session.pop('exam_result', None)
    if result:
        body = f'''
        {result_cheer(result["percent"])}
        <div class="exam-box">
          <h2>نتیجه آزمون</h2>
          <div class="muted">{result["title"]}</div>
          <div class="result-score">{to_fa_digits(result["correct"])} از {to_fa_digits(result["total"])}</div>
          <div class="muted">درصد موفقیت: {to_fa_digits(result["percent"])}٪</div>
          <div class="progress-wrap"><div class="progress-bar" style="width:{result["percent"]}%"></div></div>
          <div class="feedback ok">{result["message"]}</div>
          <div class="actions">
            <a class="btn btn-primary" href="{url_for('exam')}">آزمون فصل دیگر</a>
            <a class="btn btn-accent" href="{url_for('practice')}">شروع تمرین ضعف‌ها</a>
            <a class="btn btn-soft" href="{url_for('home')}">خانه</a>
          </div>
        </div>
        '''
        return page('exam', body)

    q = session.get('exam_q')
    idx = session.get('exam_i', 0)
    total = session.get('exam_total', 0)
    feedback = session.pop('exam_feedback', '')
    chapter_title = session.get('exam_chapter_title', '')
    if q:
        pct = int(((idx) / total) * 100) if total else 0
        choices_html = ''
        if q.get('choices'):
            buttons = []
            for c in q['choices']:
                buttons.append(
                    f'<button class="choice-btn" type="submit" name="answer" value="{c}">{c}</button>'
                )
            choices_html = f'<form method="post" action="{url_for("exam_answer")}" class="choices">{"".join(buttons)}</form>'
            input_html = ''
        else:
            input_html = f'''
            <form method="post" action="{url_for("exam_answer")}" class="inline">
              <input name="answer" autofocus placeholder="پاسخ را بنویس" style="min-width:240px">
              <button class="btn btn-soft" type="submit">ثبت پاسخ</button>
            </form>
            '''
            choices_html = ''
        body = f'''
        <div class="exam-box">
          <div class="meta">
            <div><span class="badge">{chapter_title}</span><span class="badge">{q.get("level","متوسط")}</span></div>
            <div>سؤال {to_fa_digits(idx + 1)} از {to_fa_digits(total)}</div>
          </div>
          <div class="progress-wrap"><div class="progress-bar" style="width:{pct}%"></div></div>
          <div class="q">{q["text"]}</div>
          {choices_html}
          {input_html}
          <div class="feedback">{feedback}</div>
          <div class="actions"><a class="btn btn-soft" href="{url_for('exam_reset')}">انصراف و انتخاب فصل</a></div>
        </div>
        '''
        return page('exam', body)

    chapters = Mastery.curriculum()['chapters']
    counts = Diagnostic.chapter_counts()
    progress = Diagnostic.chapter_progress(owner_id())
    cards = ''
    for ch in chapters:
        count = counts.get(ch['id'], 0)
        skills = '، '.join(s['title'] for s in ch['skills'][:3])
        info = progress.get(ch['id'])
        if info and info['done']:
            status = (
                f'<div class="status done">شرکت کردی | '
                f'{to_fa_digits(info["answered"])} سؤال زدی | '
                f'{to_fa_digits(info["correct"])} درست | '
                f'نمره {to_fa_digits(info["percent"])}٪</div>'
            )
            btn = f'<a class="btn btn-accent" href="{url_for("exam_start", chapter_id=ch["id"])}">آزمون دوباره</a>'
            card_class = 'chapter-card done-card'
        else:
            status = '<div class="status todo">هنوز شرکت نکردی</div>'
            btn = f'<a class="btn btn-primary" href="{url_for("exam_start", chapter_id=ch["id"])}">شروع آزمون این فصل</a>'
            card_class = 'chapter-card'
        cards += f'''
        <div class="{card_class}">
          <div class="num">فصل {to_fa_digits(ch["order"])}</div>
          <h3>{ch["title"]}</h3>
          <p>{skills} | بانک: {to_fa_digits(count)} سؤال</p>
          {status}
          {btn}
        </div>
        '''
    combo = progress.get('combo')
    if combo and combo['done']:
        combo_status = (
            f'<div class="muted" style="margin-top:8px">قبلاً شرکت کردی: '
            f'{to_fa_digits(combo["answered"])} سؤال | نمره {to_fa_digits(combo["percent"])}٪</div>'
        )
        combo_btn = 'آزمون ترکیبی دوباره'
    else:
        combo_status = '<div class="muted" style="margin-top:8px">هنوز در آزمون ترکیبی شرکت نکردی</div>'
        combo_btn = 'شروع آزمون ترکیبی'
    body = f'''
    {cheer_box('🎯', 'فصل‌ها منتظرن!', 'یکی رو انتخاب کن و ستاره جمع کن؛ هر فصل یه ماجراجویی جدیده')}
    <div class="card">
      <h2>آزمون فصل‌به‌فصل <span class="hero-stick">📝</span></h2>
      <div class="muted">یک فصل را انتخاب کن. روی هر کارت می‌بینی کدام فصل را شرکت کردی و چند سؤال زدی.</div>
    </div>
    <div class="chapters">{cards}</div>
    <div class="card" style="margin-top:36px">
      <h2>آزمون ترکیبی</h2>
      <div class="muted">اگر می‌خواهی از همه فصل‌ها با تمرکز روی ضعف‌ها آزمون بدهی</div>
      {combo_status}
      <div class="actions"><a class="btn btn-accent" href="{url_for('exam_start')}">{combo_btn}</a></div>
    </div>
    '''
    return page('exam', body)


@app.route('/exam/reset')
def exam_reset():
    for key in list(session.keys()):
        if key.startswith('exam_'):
            session.pop(key, None)
    return redirect(url_for('exam'))


@app.route('/exam/start')
@app.route('/exam/start/<chapter_id>')
def exam_start(chapter_id=None):
    sid = owner_id()
    chapter_title = 'آزمون ترکیبی'
    if chapter_id:
        questions = Diagnostic.chapter_exam(chapter_id, count=10)
        for ch in Mastery.curriculum()['chapters']:
            if ch['id'] == chapter_id:
                chapter_title = ch['title']
                break
    else:
        questions = Diagnostic.quick_quiz(sid, count=12)
    if not questions:
        session['exam_feedback'] = '<span class="bad">برای این فصل سؤالی پیدا نشد</span>'
        return redirect(url_for('exam'))
    session_id = Session.create(sid, 'diagnostic', chapter_id)
    session['exam_questions'] = questions
    session['exam_i'] = 0
    session['exam_correct'] = 0
    session['exam_session'] = session_id
    session['exam_total'] = len(questions)
    session['exam_q'] = questions[0]
    session['exam_chapter_title'] = chapter_title
    session.pop('exam_result', None)
    return redirect(url_for('exam'))


@app.route('/exam/answer', methods=['POST'])
def exam_answer():
    sid = owner_id()
    questions = session.get('exam_questions', [])
    i = session.get('exam_i', 0)
    if i >= len(questions):
        return redirect(url_for('exam'))
    q = questions[i]
    user = request.form.get('answer', '').strip()
    if not user:
        session['exam_feedback'] = '<span class="bad">پاسخ را وارد کن</span>'
        return redirect(url_for('exam'))
    ok = answers_match(user, q['answer'])
    Answer.add(session['exam_session'], sid, q, user, ok)
    if ok:
        session['exam_correct'] = session.get('exam_correct', 0) + 1
        Star.add(sid, 1)
        session['exam_feedback'] = f'<span class="ok">⭐ آفرین! {q.get("feedback", "")}</span>'
    else:
        session['exam_feedback'] = f'<span class="bad">🌱 پاسخ درست: {q["answer"]} — {q.get("feedback", "")}</span>'
    i += 1
    session['exam_i'] = i
    if i >= len(questions):
        Session.finish(session['exam_session'])
        correct = session.get('exam_correct', 0)
        total = session.get('exam_total', 0)
        percent = int(round((correct / total) * 100)) if total else 0
        if percent >= 80:
            message = 'عالی بود. می‌توانی سراغ فصل بعدی بروی.'
        elif percent >= 50:
            message = 'خوب بود. بهتر است تمرین همین فصل را هم بزنی.'
        else:
            message = 'اشکالی ندارد. برو تمرین همین فصل را شروع کن.'
        session['exam_result'] = {
            'title': session.get('exam_chapter_title', 'آزمون'),
            'correct': correct,
            'total': total,
            'percent': percent,
            'message': message,
        }
        session['exam_q'] = None
        session.pop('exam_questions', None)
    else:
        session['exam_q'] = questions[i]
    return redirect(url_for('exam'))


@app.route('/practice')
def practice():
    sid = owner_id()
    result = session.pop('prac_result', None)
    if result:
        again = url_for('practice_start', chapter_id=result.get('chapter_id')) if result.get('chapter_id') else url_for('practice')
        body = f'''
        {result_cheer(result["percent"])}
        <div class="exam-box">
          <h2>نمره تمرین</h2>
          <div class="muted">{result.get("chapter_title","")}</div>
          <div class="result-score">{to_fa_digits(result["percent"])}</div>
          <div class="muted">{to_fa_digits(result["correct"])} از {to_fa_digits(result["total"])} درست | {result["label"]}</div>
          <div class="progress-wrap"><div class="progress-bar" style="width:{result["percent"]}%"></div></div>
          <div class="actions">
            <a class="btn btn-accent" href="{again}">تمرین دوباره همین فصل</a>
            <a class="btn btn-primary" href="{url_for('practice')}">فصل‌های دیگر</a>
            <a class="btn btn-soft" href="{url_for('exam')}">آزمون جدید</a>
          </div>
        </div>
        '''
        return page('practice', body)

    overview = PracticePlan.chapters_overview(sid)
    if overview.get('locked'):
        body = f'''
        {cheer_box('🔒', 'اول آزمون، بعد تمرین!', 'مثل بازی مرحله‌به‌مرحله‌ست؛ اول آزمون بده تا تمرین‌ها باز بشن')}
        <div class="exam-box">
          <h2>تمرین قفل است</h2>
          <p class="q">اول باید آزمون بدهی</p>
          <div class="muted">بعد از آزمون، تمرین فصل‌به‌فصل از روی ضعف همان آزمون ساخته می‌شود.</div>
          <div class="actions"><a class="btn btn-primary" href="{url_for('exam')}">رفتن به آزمون</a></div>
        </div>
        '''
        return page('practice', body)

    q = session.get('prac_q')
    feedback = session.pop('prac_feedback', '')
    if q:
        idx = session.get('prac_i', 0)
        total = session.get('prac_total', 0)
        correct = session.get('prac_correct', 0)
        pct = int((idx / total) * 100) if total else 0
        chapter_title = session.get('prac_chapter_title', '')
        if q.get('choices'):
            buttons = [
                f'<button class="choice-btn" type="submit" name="answer" value="{c}">{c}</button>'
                for c in q['choices']
            ]
            choices_html = f'<form method="post" action="{url_for("practice_answer")}" class="choices">{"".join(buttons)}</form>'
            input_html = ''
        else:
            choices_html = ''
            input_html = f'''
            <form method="post" action="{url_for("practice_answer")}" class="inline">
              <input name="answer" autofocus placeholder="پاسخ را بنویس" style="min-width:240px">
              <button class="btn btn-accent" type="submit">ثبت پاسخ</button>
            </form>
            '''
        body = f'''
        <div class="exam-box">
          <div class="meta">
            <div><span class="badge">{chapter_title}</span><span class="badge">نمره فعلی {to_fa_digits(correct)}</span></div>
            <div>تمرین {to_fa_digits(idx + 1)} از {to_fa_digits(total)}</div>
          </div>
          <div class="progress-wrap"><div class="progress-bar" style="width:{pct}%"></div></div>
          <div class="q">{q["text"]}</div>
          {choices_html}
          {input_html}
          <div class="feedback">{feedback}</div>
          <div class="actions"><a class="btn btn-soft" href="{url_for('practice_reset')}">انصراف و انتخاب فصل</a></div>
        </div>
        '''
        return page('practice', body)

    chapters = overview['chapters']
    if not chapters:
        body = f'''
        <div class="exam-box">
          <h2>تمرین فصل‌به‌فصل</h2>
          <div class="muted">در آزمون‌ها هنوز ضعفی ثبت نشده. یک آزمون فصل بده تا تمرین همان فصل باز شود.</div>
          <div class="actions"><a class="btn btn-primary" href="{url_for('exam')}">رفتن به آزمون</a></div>
        </div>
        '''
        return page('practice', body)

    cards = ''
    for ch in chapters:
        skills = '، '.join(s['skill_title'] for s in ch['skills'][:3])
        cards += f'''
        <div class="chapter-card">
          <div class="num">فصل {to_fa_digits(ch["order"])}</div>
          <h3>{ch["title"]}</h3>
          <p class="{label_class(ch["label"])}">ضعف آزمون: {to_fa_digits(ch["avg_percent"])}٪ | {to_fa_digits(ch["weak_count"])} مهارت</p>
          <p>{skills}</p>
          <a class="btn btn-accent" href="{url_for('practice_start', chapter_id=ch['id'])}">شروع تمرین این فصل</a>
        </div>
        '''
    body = f'''
    {cheer_box('💪', 'وقت تقویت ضعفه!', 'هر تمرین درست یعنی یه مهارت قوی‌تر؛ بزن بریم')}
    <div class="card">
      <h2>تمرین فصل‌به‌فصل <span class="hero-stick">🎯</span></h2>
      <div class="muted">{who_name()} | فقط فصل‌هایی که در آزمون ضعیف بودی اینجا می‌آید</div>
    </div>
    <div class="chapters">{cards}</div>
    {cheer_grid(CHEERS[2:6])}
    '''
    return page('practice', body)


@app.route('/practice/reset')
def practice_reset():
    for key in list(session.keys()):
        if key.startswith('prac_'):
            session.pop(key, None)
    return redirect(url_for('practice'))


@app.route('/practice/start')
@app.route('/practice/start/<chapter_id>')
def practice_start(chapter_id=None):
    sid = owner_id()
    pack = PracticePlan.today_pack(sid, limit=10, chapter_id=chapter_id)
    if pack.get('locked') or not pack['questions']:
        return redirect(url_for('practice'))
    questions = pack['questions']
    chapter_title = 'تمرین ترکیبی'
    if chapter_id:
        for ch in Mastery.curriculum()['chapters']:
            if ch['id'] == chapter_id:
                chapter_title = ch['title']
                break
    session_id = Session.create(sid, 'practice', chapter_id)
    session['prac_questions'] = questions
    session['prac_i'] = 0
    session['prac_correct'] = 0
    session['prac_session'] = session_id
    session['prac_total'] = len(questions)
    session['prac_q'] = questions[0]
    session['prac_chapter_id'] = chapter_id
    session['prac_chapter_title'] = chapter_title
    session.pop('prac_result', None)
    return redirect(url_for('practice'))


@app.route('/practice/answer', methods=['POST'])
def practice_answer():
    sid = owner_id()
    if not PracticePlan.has_exam(sid):
        return redirect(url_for('practice'))
    questions = session.get('prac_questions', [])
    i = session.get('prac_i', 0)
    if i >= len(questions):
        return redirect(url_for('practice'))
    q = questions[i]
    user = request.form.get('answer', '').strip()
    if not user:
        session['prac_feedback'] = '<span class="bad">پاسخ را وارد کن</span>'
        return redirect(url_for('practice'))
    ok = answers_match(user, q['answer'])
    Answer.add(session['prac_session'], sid, q, user, ok)
    if ok:
        session['prac_correct'] = session.get('prac_correct', 0) + 1
        Star.add(sid, 2)
        session['prac_feedback'] = f'<span class="ok">🌟 عالی! {q.get("feedback", "")}</span>'
    else:
        session['prac_feedback'] = f'<span class="bad">💪 پاسخ درست: {q["answer"]} — {q.get("feedback", "")}</span>'
    i += 1
    session['prac_i'] = i
    if i >= len(questions):
        Session.finish(session['prac_session'])
        correct = session.get('prac_correct', 0)
        total = session.get('prac_total', 0)
        percent, label = PracticePlan.grade(correct, total)
        session['prac_result'] = {
            'correct': correct,
            'total': total,
            'percent': percent,
            'label': label,
            'chapter_id': session.get('prac_chapter_id'),
            'chapter_title': session.get('prac_chapter_title', ''),
        }
        session['prac_q'] = None
        session.pop('prac_questions', None)
    else:
        session['prac_q'] = questions[i]
    return redirect(url_for('practice'))


@app.route('/report')
def report():
    sid = owner_id()
    summary = Report.build_summary(sid)
    cards_data = Report.build_chapters(sid)
    cards = ''
    for ch in cards_data:
        weak_html = ''
        if ch['top_weak']:
            weak_html = f'<div class="meta-line">ضعف‌ها: {"، ".join(ch["top_weak"])}</div>'
        if ch['done']:
            exam_line = (
                f'<div class="meta-line">آزمون این فصل: {to_fa_digits(ch["answered"])} سؤال | '
                f'نمره {to_fa_digits(ch["exam_percent"])}٪</div>'
            )
        else:
            exam_line = '<div class="meta-line">هنوز در آزمون این فصل شرکت نکردی</div>'
        cards += f'''
        <div class="report-card">
          <div class="num" style="display:inline-block;background:var(--bar);color:var(--primary);border-radius:999px;padding:4px 10px;font-size:13px;margin-bottom:8px">فصل {to_fa_digits(ch["order"])}</div>
          <h3>{ch["title"]}</h3>
          <p class="hint">{ch["hint"]}</p>
          <div class="meta-line {label_class(ch["label"])}">وضعیت: {ch["label"]} | تسلط {to_fa_digits(ch["percent"])}٪</div>
          {exam_line}
          <div class="meta-line">ضعیف {to_fa_digits(ch["weak_count"])} | متوسط {to_fa_digits(ch["mid_count"])} | قوی {to_fa_digits(ch["strong_count"])}</div>
          {weak_html}
          <div class="advice">{ch["advice"]}</div>
        </div>
        '''
    if summary['percent'] >= 70:
        top = cheer_box('🏆', 'گزارش درخشان!', 'داری عالی پیش میری؛ فصل‌های ضعیف رو هم جمع کن')
    elif summary['percent'] >= 40:
        top = cheer_box('📈', 'داری پیشرفت می‌کنی!', 'هر فصل یه داستان داره؛ با تمرین نمره‌ت بالاتر میره')
    else:
        top = cheer_box('🌱', 'شروع مسیر قهرمانی', 'اول آزمون فصل‌ها، بعد تمرین؛ قدم‌به‌قدم جلو برو')
    body = f'''
    {top}
    <div class="card">
      <h2>گزارش پیشرفت <span class="hero-stick">📊</span></h2>
      <div class="muted">{summary["name"]} | کلاس {summary["class_name"]} | تاریخ {summary["date"]}</div>
      <div class="stats" style="margin-top:14px">
        <div class="stat"><div class="muted">ستاره‌ها</div><div class="v">{to_fa_digits(summary["stars"])}</div></div>
        <div class="stat"><div class="muted">پاسخ‌ها</div><div class="v">{to_fa_digits(summary["total"])}</div></div>
        <div class="stat"><div class="muted">نمره کلی</div><div class="v">{to_fa_digits(summary["percent"])}%</div></div>
      </div>
    </div>
    {cheer_grid(CHEERS[1:5])}
    <div class="report-grid">{cards}</div>
    '''
    return page('report', body)


@app.route('/report/save')
def report_save():
    sid = owner_id()
    path, _ = Report.save(sid)
    body = f'''
    <div class="card">
      <h2>گزارش</h2>
      <div class="ok feedback">فایل گزارش ذخیره شد</div>
      <div class="muted">{path}</div>
      <div class="actions"><a class="btn btn-primary" href="{url_for('report')}">بازگشت</a></div>
    </div>
    '''
    return page('report', body)


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5055, debug=False)
