from app.db import Database
from app.helper import load_json, pick_unique
from app.services.mastery import Mastery


class Diagnostic:
    @classmethod
    def questions(cls):
        return load_json('questions.json')

    @classmethod
    def by_skill(cls):
        result = {}
        for item in cls.questions():
            result.setdefault(item['skill_id'], []).append(item)
        return result

    @classmethod
    def build_quiz(cls, chapter_id=None, per_skill=2):
        by_skill = cls.by_skill()
        curriculum = Mastery.curriculum()
        chapters = curriculum['chapters']
        if chapter_id:
            chapters = [c for c in chapters if c['id'] == chapter_id]
        selected = []
        for chapter in chapters:
            for skill in chapter['skills']:
                pool = by_skill.get(skill['id'], [])
                easy = [q for q in pool if q['level'] == 'آسان']
                mid = [q for q in pool if q['level'] == 'متوسط']
                hard = [q for q in pool if q['level'] == 'سخت']
                chunk = []
                if easy:
                    chunk.extend(pick_unique(easy, 1))
                if mid and len(chunk) < per_skill:
                    chunk.extend(pick_unique(mid, per_skill - len(chunk)))
                if len(chunk) < per_skill:
                    remain = [q for q in pool if q not in chunk]
                    chunk.extend(pick_unique(remain, per_skill - len(chunk)))
                if hard and per_skill > 2:
                    extra = pick_unique([q for q in hard if q not in chunk], 1)
                    chunk.extend(extra)
                selected.extend(chunk)
        return selected

    @classmethod
    def quick_quiz(cls, student_id=None, count=12):
        mastery_rows = []
        if student_id:
            mastery_rows = Mastery.compute_for_student(student_id)
            weak = [r for r in mastery_rows if r['attempts'] == 0 or r['score'] < 0.8]
            if not weak:
                weak = mastery_rows[:8]
        else:
            skill_map = Mastery.skill_map()
            weak = [{'skill_id': sid} for sid in skill_map.keys()]

        by_skill = cls.by_skill()
        selected = []
        for row in weak:
            pool = by_skill.get(row['skill_id'], [])
            if not pool:
                continue
            selected.extend(pick_unique(pool, 1))
            if len(selected) >= count:
                break
        if len(selected) < count:
            all_q = [q for q in cls.questions() if q not in selected]
            selected.extend(pick_unique(all_q, count - len(selected)))
        return selected[:count]

    @classmethod
    def chapter_exam(cls, chapter_id, count=10):
        pool = [q for q in cls.questions() if q['chapter_id'] == chapter_id]
        if not pool:
            return []
        easy = [q for q in pool if q['level'] == 'آسان']
        mid = [q for q in pool if q['level'] == 'متوسط']
        hard = [q for q in pool if q['level'] == 'سخت']
        selected = []
        if chapter_id == 'ch1':
            integers = [q for q in pool if q.get('skill_id') == 'ch1_integer']
            selected.extend(pick_unique(integers, min(3, len(integers), count)))
        selected.extend(pick_unique([q for q in easy if q not in selected], max(2, count // 3)))
        selected.extend(pick_unique([q for q in mid if q not in selected], max(3, count // 2)))
        selected.extend(pick_unique([q for q in hard if q not in selected], max(2, count // 4)))
        if len(selected) < count:
            remain = [q for q in pool if q not in selected]
            selected.extend(pick_unique(remain, count - len(selected)))
        return selected[:count]

    @classmethod
    def chapter_counts(cls):
        counts = {}
        for item in cls.questions():
            counts[item['chapter_id']] = counts.get(item['chapter_id'], 0) + 1
        return counts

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
               WHERE a.student_id=? AND s.mode='diagnostic' AND a.chapter_id IS NOT NULL
               GROUP BY a.chapter_id""",
            (student_id,)
        ).fetchall()
        combo = conn.execute(
            """SELECT COUNT(a.id) AS answered,
                      SUM(CASE WHEN a.correct=1 THEN 1 ELSE 0 END) AS correct,
                      COUNT(DISTINCT a.session_id) AS sessions
               FROM answers a
               JOIN sessions s ON s.id = a.session_id
               WHERE a.student_id=? AND s.mode='diagnostic'
                 AND (s.chapter_id IS NULL OR s.chapter_id='')""",
            (student_id,)
        ).fetchone()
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
        if combo and (combo['answered'] or 0) > 0:
            answered = combo['answered'] or 0
            correct = combo['correct'] or 0
            percent = int(round((correct / answered) * 100)) if answered else 0
            result['combo'] = {
                'answered': answered,
                'correct': correct,
                'sessions': combo['sessions'] or 0,
                'percent': percent,
                'done': True,
            }
        return result

