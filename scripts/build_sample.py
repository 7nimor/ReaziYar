import json
import os
import random
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QPATH = os.path.join(ROOT, 'app', 'data', 'questions.json')
OUT = os.path.join(ROOT, 'app', 'data', 'sample_students.json')

random.seed(7)


def main():
    with open(QPATH, 'r', encoding='utf-8') as f:
        questions = json.load(f)
    by_skill = {}
    for q in questions:
        by_skill.setdefault(q['skill_id'], []).append(q)

    profiles = [
        ('علی', 'محمدی', 0.35, 12),
        ('زهرا', 'احمدی', 0.55, 18),
        ('رضا', 'کریمی', 0.75, 25),
        ('سارا', 'حسینی', 0.45, 15),
        ('امیر', 'رضایی', 0.65, 20),
        ('نیلوفر', 'موسوی', 0.8, 30),
    ]
    students = []
    base = datetime(2026, 11, 20, 10, 0, 0)
    for idx, (first, last, strength, stars) in enumerate(profiles):
        history = []
        for day in range(3):
            started = base + timedelta(days=day, hours=idx)
            finished = started + timedelta(minutes=20)
            answers = []
            skills = list(by_skill.keys())
            random.shuffle(skills)
            for skill_id in skills[:10]:
                q = random.choice(by_skill[skill_id])
                correct = random.random() < strength
                if skill_id.startswith('ch2') or skill_id.startswith('ch6'):
                    correct = random.random() < max(0.15, strength - 0.2)
                answers.append({
                    'question_id': q['id'],
                    'skill_id': q['skill_id'],
                    'chapter_id': q['chapter_id'],
                    'user_answer': q['answer'] if correct else '0',
                    'correct': correct,
                    'level': q['level'],
                    'answered_at': (started + timedelta(minutes=len(answers))).strftime('%Y-%m-%d %H:%M:%S'),
                })
            history.append({
                'mode': 'diagnostic' if day == 0 else 'practice',
                'chapter_id': None,
                'started_at': started.strftime('%Y-%m-%d %H:%M:%S'),
                'finished_at': finished.strftime('%Y-%m-%d %H:%M:%S'),
                'answers': answers,
            })
        students.append({
            'first_name': first,
            'last_name': last,
            'class_name': 'ششم الف',
            'stars': stars,
            'history': history,
        })

    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(students, f, ensure_ascii=False, indent=2)
    print(len(students), 'students ->', OUT)


if __name__ == '__main__':
    main()
