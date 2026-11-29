from collections import defaultdict

from app.db import Database
from app.helper import pick_unique
from app.services.diagnostic import Diagnostic
from app.services.mastery import Mastery


class PracticePlan:
    @classmethod
    def has_exam(cls, student_id):
        conn = Database.connect()
        row = conn.execute(
            """SELECT COUNT(*) AS c FROM sessions
               WHERE student_id=? AND mode='diagnostic' AND finished_at IS NOT NULL""",
            (student_id,)
        ).fetchone()
        conn.close()
        return row['c'] > 0

    @classmethod
    def exam_answers(cls, student_id):
        conn = Database.connect()
        rows = conn.execute(
            """SELECT a.* FROM answers a
               JOIN sessions s ON s.id = a.session_id
               WHERE a.student_id=? AND s.mode='diagnostic'
               ORDER BY a.answered_at""",
            (student_id,)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @classmethod
    def chapter_progress(cls, student_id):
        conn = Database.connect()
        rows = conn.execute(
            """SELECT a.chapter_id,
                      COUNT(a.id) AS answered,
                      SUM(CASE WHEN a.correct=1 THEN 1 ELSE 0 END) AS correct,
                      COUNT(DISTINCT a.session_id) AS sessions
               FROM answers a
               JOIN sessions s ON s.id = a.session_id
               WHERE a.student_id=? AND s.mode='practice' AND a.chapter_id IS NOT NULL
               GROUP BY a.chapter_id""",
            (student_id,)
        ).fetchall()
        conn.close()
        result = {}
        for row in rows:
            answered = row['answered'] or 0
            correct = row['correct'] or 0
            percent = int(round((correct / answered) * 100)) if answered else 0
            result[row['chapter_id']] = {
                'answered': answered,
                'correct': correct,
                'sessions': row['sessions'] or 0,
                'percent': percent,
                'done': answered > 0,
            }
        return result

    @classmethod
    def weak_skills_from_exam(cls, student_id, chapter_id=None):
        answers = cls.exam_answers(student_id)
        if not answers:
            return []
        skill_map = Mastery.skill_map()
        buckets = {}
        for ans in answers:
            sid = ans['skill_id']
            meta = skill_map.get(sid)
            if not meta:
                continue
            if chapter_id and meta['chapter_id'] != chapter_id:
                continue
            buckets.setdefault(sid, {'correct': 0, 'total': 0})
            buckets[sid]['total'] += 1
            if ans['correct']:
                buckets[sid]['correct'] += 1
        rows = []
        for skill_id, data in buckets.items():
            meta = skill_map[skill_id]
            score = data['correct'] / data['total'] if data['total'] else 0
            if score >= 0.8:
                continue
            needed = 15 if score < 0.5 else 8
            rows.append({
                'skill_id': skill_id,
                'skill_title': meta['skill_title'],
                'chapter_id': meta['chapter_id'],
                'chapter_title': meta['chapter_title'],
                'score': round(score, 3),
                'percent': int(round(score * 100)),
                'label': 'ضعیف' if score < 0.5 else 'متوسط',
                'needed_practice': needed,
                'wrong': data['total'] - data['correct'],
                'total': data['total'],
            })
        rows.sort(key=lambda x: (x['score'], -x['wrong']))
        return rows

    @classmethod
    def chapters_overview(cls, student_id):
        if not cls.has_exam(student_id):
            return {'locked': True, 'chapters': []}
        weak = cls.weak_skills_from_exam(student_id)
        by_chapter = defaultdict(list)
        for row in weak:
            by_chapter[row['chapter_id']].append(row)
        curriculum = Mastery.curriculum()['chapters']
        chapters = []
        for ch in curriculum:
            items = by_chapter.get(ch['id'], [])
            if not items:
                continue
            avg = int(round(sum(i['percent'] for i in items) / len(items)))
            practice_count = sum(min(i['needed_practice'], 8) for i in items)
            chapters.append({
                'id': ch['id'],
                'title': ch['title'],
                'order': ch['order'],
                'weak_count': len(items),
                'avg_percent': avg,
                'practice_count': practice_count,
                'skills': items,
                'label': 'ضعیف' if avg < 50 else 'متوسط',
            })
        chapters.sort(key=lambda x: x['order'])
        return {'locked': False, 'chapters': chapters}

    @classmethod
    def build(cls, student_id, max_skills=5, chapter_id=None):
        if not cls.has_exam(student_id):
            return {
                'locked': True,
                'items': [],
                'total_questions': 0,
                'questions': [],
                'message': 'اول باید یک آزمون بدهی. بعد تمرین‌ها بر اساس ضعف همان آزمون می‌آید.',
            }
        focus = cls.weak_skills_from_exam(student_id, chapter_id=chapter_id)
        if not focus:
            return {
                'locked': False,
                'items': [],
                'total_questions': 0,
                'questions': [],
                'message': 'در این فصل ضعفی از آزمون پیدا نشد.',
                'strong': True,
                'chapter_id': chapter_id,
            }
        if not chapter_id:
            focus = focus[:max_skills]
        answered_ids = {a['question_id'] for a in cls.exam_answers(student_id)}
        by_skill = Diagnostic.by_skill()
        plan = []
        all_questions = []
        for row in focus:
            pool = [q for q in by_skill.get(row['skill_id'], []) if q['id'] not in answered_ids]
            if not pool:
                pool = by_skill.get(row['skill_id'], [])
            needed = min(row['needed_practice'], 8)
            chosen = pick_unique(pool, needed)
            if len(chosen) < needed and pool:
                while len(chosen) < needed:
                    chosen.extend(pick_unique(pool, 1))
                chosen = chosen[:needed]
            plan.append({
                'skill_id': row['skill_id'],
                'skill_title': row['skill_title'],
                'chapter_id': row['chapter_id'],
                'chapter_title': row['chapter_title'],
                'score': row['score'],
                'percent': row['percent'],
                'label': row['label'],
                'count': len(chosen),
                'wrong': row['wrong'],
                'questions': chosen,
            })
            all_questions.extend(chosen)
        total = sum(p['count'] for p in plan)
        title = plan[0]['chapter_title'] if chapter_id and plan else 'چند فصل'
        return {
            'locked': False,
            'items': plan,
            'total_questions': total,
            'questions': all_questions,
            'chapter_id': chapter_id,
            'message': f'تمرین فصل {title}: {total} سؤال از روی ضعف آزمون',
        }

    @classmethod
    def today_pack(cls, student_id, limit=10, chapter_id=None):
        plan = cls.build(student_id, chapter_id=chapter_id)
        if plan.get('locked'):
            return {'locked': True, 'questions': [], 'count': 0, 'plan': plan}
        questions = plan['questions'][:limit]
        return {
            'locked': False,
            'questions': questions,
            'count': len(questions),
            'plan': plan,
            'chapter_id': chapter_id,
        }

    @classmethod
    def grade(cls, correct, total):
        if total <= 0:
            return 0, 'بدون نمره'
        percent = int(round((correct / total) * 100))
        if percent >= 90:
            label = 'عالی'
        elif percent >= 75:
            label = 'خوب'
        elif percent >= 50:
            label = 'قابل قبول'
        else:
            label = 'نیاز به تلاش بیشتر'
        return percent, label
