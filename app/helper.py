import json
import os
import re
import sys
import random
from datetime import datetime
from fractions import Fraction

import arabic_reshaper
from bidi.algorithm import get_display


def _base_dir():
    if getattr(sys, 'frozen', False):
        return getattr(sys, '_MEIPASS', os.path.dirname(sys.executable))
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _writable_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


BASE_DIR = _base_dir()
WRITE_DIR = _writable_dir()
DATA_DIR = os.path.join(BASE_DIR, 'app', 'data')
ASSETS_DIR = os.path.join(BASE_DIR, 'assets')
FONT_PATH = os.path.join(ASSETS_DIR, 'fonts', 'Vazirmatn-Regular.ttf')
LOGO_PATH = os.path.join(ASSETS_DIR, 'logo.png')
ICON_PATH = os.path.join(ASSETS_DIR, 'app.ico')
DB_PATH = (
    os.path.join(WRITE_DIR, 'app', 'data', 'riaziyar_user.db')
    if not getattr(sys, 'frozen', False)
    else os.path.join(WRITE_DIR, 'riaziyar_user.db')
)
CREDIT_TEXT = (
    'این محصول حاصل تلاش معلم کلاس ششم مدرسه شهید نیک‌نژاد '
    'ناحیه ۴ کرج، نیما اورنگی تهیه شده است.'
)


def fa(text):
    if text is None:
        return ''
    text = str(text)
    if sys.platform == 'win32':
        return text
    try:
        reshaper = arabic_reshaper.ArabicReshaper(configuration={
            'delete_harakat': False,
            'support_ligatures': True,
        })
        return get_display(reshaper.reshape(text))
    except Exception:
        try:
            return get_display(arabic_reshaper.reshape(text))
        except Exception:
            return text


def to_fa_digits(value):
    en = '0123456789'
    fa_digits = '۰۱۲۳۴۵۶۷۸۹'
    result = str(value)
    for i, d in enumerate(en):
        result = result.replace(d, fa_digits[i])
    return result


def frac_html(num, den):
    return (
        f'<span class="frac"><span>{to_fa_digits(num)}</span>'
        f'<span>{to_fa_digits(den)}</span></span>'
    )


def math_expr_html(expr):
    text = str(expr)
    text = re.sub(
        r'(?<![\d.])(\d+)\s*/\s*(\d+)(?![\d.])',
        lambda m: frac_html(m.group(1), m.group(2)),
        text,
    )
    text = text.replace('×', '<span class="mop">×</span>')
    text = text.replace('÷', '<span class="mop">÷</span>')
    text = text.replace('+', '<span class="mop">+</span>')
    text = text.replace(' - ', '<span class="mop">−</span>')
    return text


def inline_math(expr):
    return f'<span class="math-ans">{to_fa_digits(expr)}</span>'


def question_html(text):
    if not text:
        return ''
    text = str(text)
    num = r'[0-9۰-۹]+(?:[./٫][0-9۰-۹]+)?'
    op = r'\s*[+\-−×÷*]\s*'
    pattern = re.compile(rf'(?<![0-9۰-۹./٫]){num}(?:{op}{num})+')

    def wrap_part(part):
        if not part or part.startswith('<'):
            return part
        return pattern.sub(lambda m: inline_math(m.group(0)), part)

    parts = re.split(r'(<[^>]+>)', text)
    return ''.join(wrap_part(p) for p in parts)


def answer_html(value):
    text = str(value).strip()
    if '/' in text and text.count('/') == 1:
        a, b = text.split('/')
        if a.strip().lstrip('-').isdigit() and b.strip().isdigit():
            html = frac_html(a.strip(), b.strip())
            if a.strip().startswith('-'):
                return f'<span class="math-ans">{html}</span>'
            return html
    fa_text = to_fa_digits(text)
    if re.search(r'[0-9۰-۹]', fa_text):
        return f'<span class="math-ans">{fa_text}</span>'
    return fa_text


def math_question(title, expr):
    return f'{title}<div class="math-line">{math_expr_html(expr)}</div>'


def needs_frac_input(question):
    if not question:
        return False
    if question.get('chapter_id') == 'ch2':
        return True
    return '/' in str(question.get('answer', ''))


def read_user_answer(form):
    answer = (form.get('answer') or '').strip()
    if answer:
        return answer
    num = (form.get('num') or '').strip()
    den = (form.get('den') or '').strip()
    if num and den:
        return f'{num}/{den}'
    if num:
        return num
    return ''


def load_json(name):
    path = os.path.join(DATA_DIR, name)
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_json(name, data):
    path = os.path.join(DATA_DIR, name)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def now_str():
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def gregorian_to_jalali(gy, gm, gd):
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    if gy > 1600:
        jy = 979
        gy -= 1600
    else:
        jy = 0
        gy -= 621
    gy2 = gy + 1 if gm > 2 else gy
    days = 365 * gy + (gy2 + 3) // 4 - (gy2 + 99) // 100 + (gy2 + 399) // 400 - 80 + gd + g_d_m[gm - 1]
    jy += 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm = 1 + days // 31
        jd = 1 + days % 31
    else:
        jm = 7 + (days - 186) // 30
        jd = 1 + (days - 186) % 30
    return jy, jm, jd


def fa_today():
    now = datetime.now()
    jy, jm, jd = gregorian_to_jalali(now.year, now.month, now.day)
    return to_fa_digits(f'{jy}/{jm:02d}/{jd:02d}')


def normalize_answer(value):
    if value is None:
        return ''
    text = str(value).strip()
    text = text.replace('ي', 'ی').replace('ك', 'ک')
    text = text.replace(' ', '').replace('،', ',').replace('٫', '.')
    text = text.replace('−', '-').replace('–', '-').replace('—', '-')
    fa_digits = '۰۱۲۳۴۵۶۷۸۹'
    en = '0123456789'
    for i, d in enumerate(fa_digits):
        text = text.replace(d, en[i])
    if text.startswith('منفی'):
        text = '-' + text[4:]
    return text


def answers_match(user_answer, correct_answer):
    u = normalize_answer(user_answer)
    c = normalize_answer(correct_answer)
    if u == c:
        return True
    try:
        return Fraction(u) == Fraction(c)
    except Exception:
        pass
    try:
        return abs(float(u) - float(c)) < 1e-6
    except Exception:
        return False


def mastery_label(score):
    if score < 0.5:
        return 'ضعیف'
    if score < 0.8:
        return 'متوسط'
    return 'قوی'


def practice_count_for_score(score):
    if score < 0.5:
        return 15
    if score < 0.8:
        return 8
    return 3


def needed_practice(percent):
    return practice_count_for_score((percent or 0) / 100.0)


def pick(items, k=1):
    items = list(items)
    if not items:
        return []
    k = min(k, len(items))
    return random.sample(items, k)


def pick_unique(items, count):
    items = list(items)
    random.shuffle(items)
    return items[:min(count, len(items))]


def level_weight(level):
    if level == 'آسان':
        return 1.0
    if level == 'سخت':
        return 1.4
    return 1.2
