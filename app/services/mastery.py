from collections import defaultdict

from app.helper import load_json, level_weight, mastery_label, practice_count_for_score
from app.models import Answer


class Mastery:
    @classmethod
    def curriculum(cls):
        return load_json('curriculum.json')

    @classmethod
    def skill_map(cls):
        result = {}
        for chapter in cls.curriculum()['chapters']:
            for skill in chapter['skills']:
                result[skill['id']] = {
                    'skill_id': skill['id'],
                    'skill_title': skill['title'],
                    'chapter_id': chapter['id'],
                    'chapter_title': chapter['title'],
                    'order': chapter['order'],
                }
        return result

    @classmethod
    def compute_for_student(cls, student_id):
        answers = Answer.by_student(student_id)
        buckets = defaultdict(list)
        for ans in answers:
            buckets[ans['skill_id']].append(ans)

        skill_map = cls.skill_map()
        rows = []
        for skill_id, meta in skill_map.items():
            items = buckets.get(skill_id, [])
            if not items:
                score = 0.0
                attempts = 0
            else:
                total_w = 0.0
                got = 0.0
                for i, item in enumerate(items):
                    freshness = 0.7 + 0.3 * ((i + 1) / len(items))
                    w = level_weight(item.get('level') or 'متوسط') * freshness
                    total_w += w
                    if item['correct']:
                        got += w
                score = got / total_w if total_w else 0.0
                attempts = len(items)
            rows.append({
                'skill_id': skill_id,
                'skill_title': meta['skill_title'],
                'chapter_id': meta['chapter_id'],
                'chapter_title': meta['chapter_title'],
                'order': meta['order'],
                'score': round(score, 3),
                'percent': int(round(score * 100)) if attempts else 0,
                'label': mastery_label(score) if attempts else 'نامشخص',
                'attempts': attempts,
                'needed_practice': practice_count_for_score(score) if attempts else 0,
            })
        rows.sort(key=lambda x: (x['score'], -x['order']))
        return rows

    @classmethod
    def chapter_summary(cls, student_id):
        rows = cls.compute_for_student(student_id)
        chapters = defaultdict(list)
        for row in rows:
            chapters[row['chapter_id']].append(row)
        result = []
        curriculum = {c['id']: c for c in cls.curriculum()['chapters']}
        for chapter_id, skills in chapters.items():
            avg = sum(s['score'] for s in skills) / len(skills)
            result.append({
                'chapter_id': chapter_id,
                'chapter_title': curriculum[chapter_id]['title'],
                'order': curriculum[chapter_id]['order'],
                'score': round(avg, 3),
                'percent': int(round(avg * 100)),
                'label': mastery_label(avg),
                'skills': skills,
            })
        result.sort(key=lambda x: x['order'])
        return result

    @classmethod
    def class_weaknesses(cls):
        from app.models import Student
        tallies = defaultdict(lambda: {'sum': 0.0, 'count': 0, 'title': '', 'chapter': ''})
        for student in Student.all():
            for row in cls.compute_for_student(student['id']):
                key = row['skill_id']
                tallies[key]['sum'] += row['score']
                tallies[key]['count'] += 1
                tallies[key]['title'] = row['skill_title']
                tallies[key]['chapter'] = row['chapter_title']
        ranked = []
        for skill_id, data in tallies.items():
            avg = data['sum'] / data['count'] if data['count'] else 0
            ranked.append({
                'skill_id': skill_id,
                'skill_title': data['title'],
                'chapter_title': data['chapter'],
                'avg_percent': int(round(avg * 100)),
                'label': mastery_label(avg),
            })
        ranked.sort(key=lambda x: x['avg_percent'])
        return ranked
