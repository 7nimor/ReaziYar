import random
from collections import defaultdict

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
        for item in cls.unique_questions():
            result.setdefault(item['skill_id'], []).append(item)
        return result

    @classmethod
    def unique_questions(cls, chapter_id=None):
        seen = set()
        result = []
        for item in cls.questions():
            if chapter_id and item['chapter_id'] != chapter_id:
                continue
            key = item['text'].strip()
            if key in seen:
                continue
            seen.add(key)
            result.append(item)
        return result

    @classmethod
    def answered_ids(cls, student_id, chapter_id=None, mode='diagnostic'):
        if not student_id:
            return set()
        conn = Database.connect()
        if chapter_id:
            rows = conn.execute(
                """SELECT DISTINCT a.question_id FROM answers a
                   JOIN sessions s ON s.id = a.session_id
                   WHERE a.student_id=? AND s.mode=? AND a.chapter_id=?""",
                (student_id, mode, chapter_id)
            ).fetchall()
        else:
            rows = conn.execute(
                """SELECT DISTINCT a.question_id FROM answers a
                   JOIN sessions s ON s.id = a.session_id
                   WHERE a.student_id=? AND s.mode=?""",
                (student_id, mode)
            ).fetchall()
        conn.close()
        return {row['question_id'] for row in rows}

    @classmethod
    def build_quiz(cls, chapter_id=None, per_skill=2):
        by_skill = cls.by_skill()
        curriculum = Mastery.curriculum()
        chapters = curriculum['chapters']
        if chapter_id:
            chapters = [c for c in chapters if c['id'] == chapter_id]
        selected = []
        seen_ids = set()
        for chapter in chapters:
            for skill in chapter['skills']:
                pool = [q for q in by_skill.get(skill['id'], []) if q['id'] not in seen_ids]
                easy = [q for q in pool if q['level'] == 'آسان']
                mid = [q for q in pool if q['level'] == 'متوسط']
                hard = [q for q in pool if q['level'] == 'سخت']
                chunk = []
                if easy:
                    chunk.extend(pick_unique(easy, 1))
                if mid and len(chunk) < per_skill:
                    chunk.extend(pick_unique([q for q in mid if q not in chunk], per_skill - len(chunk)))
                if len(chunk) < per_skill:
                    remain = [q for q in pool if q not in chunk]
                    chunk.extend(pick_unique(remain, per_skill - len(chunk)))
                if hard and per_skill > 2:
                    extra = pick_unique([q for q in hard if q not in chunk], 1)
                    chunk.extend(extra)
                for q in chunk:
                    seen_ids.add(q['id'])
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
        answered = cls.answered_ids(student_id) if student_id else set()
        selected = []
        seen_ids = set()
        seen_texts = set()
        for row in weak:
            pool = by_skill.get(row['skill_id'], [])
            if not pool:
                continue
            fresh = [q for q in pool if q['id'] not in answered and q['id'] not in seen_ids]
            pool = fresh or [q for q in pool if q['id'] not in seen_ids]
            picked = pick_unique(pool, 1)
            for q in picked:
                if q['text'].strip() in seen_texts:
                    continue
                selected.append(q)
                seen_ids.add(q['id'])
                seen_texts.add(q['text'].strip())
            if len(selected) >= count:
                break
        if len(selected) < count:
            all_q = [
                q for q in cls.unique_questions()
                if q['id'] not in seen_ids and q['text'].strip() not in seen_texts
            ]
            fresh = [q for q in all_q if q['id'] not in answered]
            remain = fresh or all_q
            for q in pick_unique(remain, count - len(selected)):
                selected.append(q)
                seen_ids.add(q['id'])
                seen_texts.add(q['text'].strip())
        return selected[:count]

    @classmethod
    def chapter_exam(cls, chapter_id, count=10, student_id=None):
        pool = cls.unique_questions(chapter_id)
        if not pool:
            return []
        answered = cls.answered_ids(student_id, chapter_id) if student_id else set()
        by_skill = defaultdict(list)
        for q in pool:
            by_skill[q['skill_id']].append(q)
        for skill_id, items in by_skill.items():
            fresh = [q for q in items if q['id'] not in answered]
            old = [q for q in items if q['id'] in answered]
            random.shuffle(fresh)
            random.shuffle(old)
            by_skill[skill_id] = fresh + old
        skills = list(by_skill.keys())
        random.shuffle(skills)
        selected = []
        seen_texts = set()
        while len(selected) < count:
            progressed = False
            for skill_id in skills:
                bucket = by_skill.get(skill_id) or []
                while bucket:
                    q = bucket.pop(0)
                    key = q['text'].strip()
                    if key in seen_texts:
                        continue
                    selected.append(q)
                    seen_texts.add(key)
                    progressed = True
                    break
                if len(selected) >= count:
                    break
            if not progressed:
                break
        return selected[:count]

    @classmethod
    def chapter_counts(cls):
        counts = {}
        for item in cls.unique_questions():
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
