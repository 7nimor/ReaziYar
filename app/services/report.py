import os

from app.helper import WRITE_DIR, fa_today, to_fa_digits
from app.models import Student, Star, Answer
from app.services.diagnostic import Diagnostic
from app.services.mastery import Mastery
from app.services.practice_plan import PracticePlan


CHAPTER_HINTS = {
    'ch1': 'عددنویسی، الگو و بخش‌پذیری پایه محاسبات بعدی است.',
    'ch2': 'کسرها برای درصد و تناسب خیلی مهم‌اند.',
    'ch3': 'اعشار در اندازه‌گیری و مسائل روزمره زیاد استفاده می‌شود.',
    'ch4': 'تقارن و مختصات پایه‌ای برای هندسه است.',
    'ch5': 'اندازه‌گیری به درک شکل‌ها و واحدها کمک می‌کند.',
    'ch6': 'تناسب و درصد در خرید و آمار خیلی کاربردی است.',
    'ch7': 'تقریب برای تخمین سریع و بررسی جواب لازم است.',
}


class Report:
    @classmethod
    def advice(cls, label, weak_skills):
        names = '، '.join(s['skill_title'] for s in weak_skills[:2]) if weak_skills else ''
        if label == 'ضعیف':
            if names:
                return f'تو می‌تونی! فقط یه تمرین کوتاه روی {names} بزن و ببین چقدر جلو میفتی.'
            return 'شروع مسیر قهرمانیه؛ چند تمرین این فصل بزن و ستاره‌هات رو زیاد کن.'
        if label == 'متوسط':
            if names:
                return f'داری عالی پیش میری! با یک دور تمرین روی {names} می‌ترکونی.'
            return 'نیمه‌راه قهرمانی؛ چند تمرین دیگه و این فصل مال خودته.'
        return 'آفرین قهرمان! یه مرور کوتاه بزن تا این فصل همیشه تو جیب بماند.'

    @classmethod
    def build_chapters(cls, student_id):
        chapters = Mastery.chapter_summary(student_id)
        progress = Diagnostic.chapter_progress(student_id)
        cards = []
        for ch in chapters:
            skills = ch.get('skills', [])
            weak = [s for s in skills if s['label'] == 'ضعیف' and s['attempts'] > 0]
            mid = [s for s in skills if s['label'] == 'متوسط' and s['attempts'] > 0]
            strong = [s for s in skills if s['label'] == 'قوی']
            info = progress.get(ch['chapter_id'], {})
            answered = info.get('answered', 0)
            cards.append({
                'chapter_id': ch['chapter_id'],
                'title': ch['chapter_title'],
                'order': ch['order'],
                'percent': ch['percent'],
                'label': ch['label'],
                'hint': CHAPTER_HINTS.get(ch['chapter_id'], ''),
                'advice': cls.advice(ch['label'], weak or mid),
                'weak_count': len(weak),
                'mid_count': len(mid),
                'strong_count': len(strong),
                'answered': answered,
                'exam_percent': info.get('percent', 0),
                'done': bool(info.get('done')),
                'top_weak': [s['skill_title'] for s in weak[:3]],
            })
        cards.sort(key=lambda x: x['order'])
        return cards

    @classmethod
    def build_summary(cls, student_id):
        student = Student.get(student_id)
        stars = Star.get(student_id)
        answers = Answer.by_student(student_id)
        correct = sum(1 for a in answers if a['correct'])
        total = len(answers)
        percent = int(round((correct / total) * 100)) if total else 0
        has_exam = PracticePlan.has_exam(student_id)
        return {
            'name': Student.full_name(student),
            'class_name': 'ششم',
            'stars': stars,
            'total': total,
            'correct': correct,
            'percent': percent,
            'has_exam': has_exam,
            'date': fa_today(),
        }

    @classmethod
    def build_text(cls, student_id):
        summary = cls.build_summary(student_id)
        cards = cls.build_chapters(student_id)
        lines = [
            'گزارش ریاضی‌یار ششم',
            '=' * 28,
            f'دانش‌آموز: {summary["name"]}',
            f'کلاس: {summary["class_name"]}',
            f'تاریخ: {summary["date"]}',
            f'ستاره‌ها: {to_fa_digits(summary["stars"])}',
            f'پاسخ‌ها: {to_fa_digits(summary["total"])} | درست: {to_fa_digits(summary["correct"])} | نمره کلی: {to_fa_digits(summary["percent"])}٪',
            '',
            'گزارش فصل‌ها:',
        ]
        for ch in cards:
            lines.append(f'فصل {to_fa_digits(ch["order"])}: {ch["title"]}')
            lines.append(f'  وضعیت: {ch["label"]} ({to_fa_digits(ch["percent"])}٪)')
            lines.append(f'  توضیح: {ch["hint"]}')
            lines.append(f'  پیشنهاد: {ch["advice"]}')
            if ch['answered']:
                lines.append(f'  سؤال‌های آزمون: {to_fa_digits(ch["answered"])} | نمره آزمون: {to_fa_digits(ch["exam_percent"])}٪')
            else:
                lines.append('  هنوز در آزمون این فصل شرکت نکرده')
            if ch['top_weak']:
                lines.append(f'  ضعف‌ها: {"، ".join(ch["top_weak"])}')
            lines.append('')
        lines.append('تهیه‌کننده: نیما اورنگی | ریاضی‌یار')
        return '\n'.join(lines)

    @classmethod
    def save(cls, student_id):
        text = cls.build_text(student_id)
        out_dir = os.path.join(WRITE_DIR, 'reports')
        os.makedirs(out_dir, exist_ok=True)
        student = Student.get(student_id)
        name = f"{student['first_name']}_{student['last_name']}"
        path = os.path.join(out_dir, f'report_{student_id}_{name}.txt')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text)
        return path, text
