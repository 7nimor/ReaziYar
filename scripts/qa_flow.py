import re
import sys
from html import unescape
from http.cookiejar import CookieJar
from urllib.parse import urlencode
from urllib.request import Request, build_opener, HTTPCookieProcessor

ROOT = __file__.rsplit('/scripts', 1)[0]
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app.helper import load_json
from app.services.diagnostic import Diagnostic
from app.services.practice_plan import PracticePlan
from app.services.report import Report
from app.models import Student, Star, Answer

BASE = 'http://127.0.0.1:5055'
CHAPTERS = ['ch1', 'ch2', 'ch3', 'ch4', 'ch5', 'ch6', 'ch7']


class Client:
    def __init__(self):
        self.opener = build_opener(HTTPCookieProcessor(CookieJar()))

    def get(self, path):
        return self.opener.open(BASE + path).read().decode('utf-8')

    def post(self, path, data):
        req = Request(BASE + path, data=urlencode(data).encode(), method='POST')
        return self.opener.open(req).read().decode('utf-8')


def bank_map():
    by_text = {}
    for q in load_json('questions.json'):
        by_text[q['text'].strip()] = q
    return by_text


def extract_q(html):
    m = re.search(r'<div class="q">(.*?)</div>', html, re.S)
    if not m:
        return None
    return unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip()


def extract_choices(html):
    return re.findall(r'name="answer" value="([^"]*)"', html)


def run():
    issues = []
    bank = bank_map()
    c = Client()

    html = c.get('/')
    if 'خوش آمدی' in html or 'first_name' in html:
        html = c.post('/welcome', {'first_name': 'نیما', 'last_name': 'اورنگی'})
        print('welcome:', 'خانه' in html or 'سلام' in html or c.get('/'))
    home = c.get('/')
    if 'نیما' not in home and 'اورنگی' not in home:
        issues.append('نام بعد از خوش‌آمد در خانه دیده نشد')
    print('home ok')

    miss_skills = {
        'ch1': 2,
        'ch2': 3,
        'ch3': 2,
        'ch4': 2,
        'ch5': 2,
        'ch6': 2,
        'ch7': 2,
    }

    for ch in CHAPTERS:
        html = c.get(f'/exam/start/{ch}')
        missed = 0
        want_miss = miss_skills.get(ch, 0)
        for i in range(12):
            text = extract_q(html)
            if not text:
                if 'نتیجه' in html or 'result-score' in html or 'آفرین' in html or 'نمره' in html:
                    print(f'{ch}: finished after {i} qs')
                    break
                issues.append(f'{ch}: سؤال پیدا نشد در گام {i}')
                print(html[html.find('main'):html.find('main') + 500] if 'main' in html else html[:400])
                break
            q = bank.get(text)
            if not q:
                issues.append(f'{ch}: سؤال در بانک نبود: {text[:80]}')
                ans = '1'
            else:
                ans = str(q['answer'])
                if missed < want_miss:
                    if q.get('choices'):
                        wrongs = [x for x in q['choices'] if x != ans]
                        ans = wrongs[0] if wrongs else 'غلط'
                    else:
                        ans = '0' if ans != '0' else '1'
                    missed += 1
            choices = extract_choices(html)
            if choices and 'choice-btn' in html:
                if ans not in choices:
                    ans = choices[0]
            html = c.post('/exam/answer', {'answer': ans})
        else:
            issues.append(f'{ch}: آزمون تمام نشد')

    prac = c.get('/practice')
    if 'قفل' in prac:
        issues.append('تمرین هنوز قفل است بعد از آزمون')
        print('practice locked')
    else:
        print('practice unlocked')
        overview = PracticePlan.chapters_overview(Student.ensure_owner())
        print('practice chapters:', [ch['id'] for ch in overview.get('chapters', [])])
        for ch in overview.get('chapters', [])[:5]:
            html = c.get(f"/practice/start/{ch['id']}")
            for i in range(14):
                text = extract_q(html)
                if not text:
                    if 'نمره تمرین' in html or 'result-score' in html:
                        print(f"practice {ch['id']}: done")
                        break
                    issues.append(f"practice {ch['id']}: سؤال نیست گام {i}")
                    break
                q = bank.get(text)
                ans = str(q['answer']) if q else '1'
                choices = extract_choices(html)
                if choices and 'choice-btn' in html and ans not in choices:
                    ans = choices[0]
                html = c.post('/practice/answer', {'answer': ans})

    report = c.get('/report')
    if 'هنوز آزمونی' in report:
        issues.append('گزارش خالی ماند با وجود آزمون')
    cards = Report.build_chapters(Student.ensure_owner())
    print('report chapters:', len(cards), [c['title'] for c in cards])
    sid = Student.ensure_owner()
    print('stars', Star.get(sid), 'answers', len(Answer.by_student(sid)))

    print('ISSUES', len(issues))
    for item in issues:
        print(' -', item)
    return issues


if __name__ == '__main__':
    problems = run()
    sys.exit(1 if problems else 0)
