from app.helper import fa_today, mastery_label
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
        exam_progress = Diagnostic.chapter_progress(student_id)
        practice_progress = PracticePlan.chapter_progress(student_id)
        cards = []
        for ch in chapters:
            skills = ch.get('skills', [])
            attempted = [s for s in skills if s['attempts'] > 0]
            exam = exam_progress.get(ch['chapter_id'], {})
            prac = practice_progress.get(ch['chapter_id'], {})
            exam_answered = exam.get('answered', 0)
            exam_sessions = exam.get('sessions', 0)
            practice_answered = prac.get('answered', 0)
            practice_sessions = prac.get('sessions', 0)
            if not exam_answered and not practice_answered and not attempted:
                continue
            weak = [s for s in attempted if s['label'] == 'ضعیف']
            mid = [s for s in attempted if s['label'] == 'متوسط']
            strong = [s for s in attempted if s['label'] == 'قوی']
            if attempted:
                avg = sum(s['score'] for s in attempted) / len(attempted)
                percent = int(round(avg * 100))
                label = mastery_label(avg)
            elif exam_answered:
                percent = exam.get('percent', 0)
                label = mastery_label(percent / 100)
            else:
                percent = prac.get('percent', 0)
                label = mastery_label(percent / 100) if practice_answered else 'نامشخص'
            cards.append({
                'chapter_id': ch['chapter_id'],
                'title': ch['chapter_title'],
                'order': ch['order'],
                'percent': percent,
                'label': label,
                'hint': CHAPTER_HINTS.get(ch['chapter_id'], ''),
                'advice': cls.advice(label, weak or mid),
                'weak_count': len(weak),
                'mid_count': len(mid),
                'strong_count': len(strong),
                'answered': exam_answered,
                'exam_sessions': exam_sessions,
                'exam_percent': exam.get('percent', 0),
                'practice_answered': practice_answered,
                'practice_sessions': practice_sessions,
                'practice_percent': prac.get('percent', 0),
                'done': bool(exam.get('done')),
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
