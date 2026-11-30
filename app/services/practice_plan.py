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
    def examined_chapter_ids(cls, student_id):
        conn = Database.connect()
        rows = conn.execute(
            """SELECT DISTINCT a.chapter_id FROM answers a
               JOIN sessions s ON s.id = a.session_id
               WHERE a.student_id=? AND s.mode='diagnostic'
                 AND a.chapter_id IS NOT NULL AND a.chapter_id != ''
                 AND s.finished_at IS NOT NULL""",
            (student_id,)
        ).fetchall()
        conn.close()
        return {row['chapter_id'] for row in rows if row['chapter_id']}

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
    def skill_stats_from_exam(cls, student_id, chapter_id=None):
        answers = cls.exam_answers(student_id)
        if not answers:
            return []
        skill_map = Mastery.skill_map()
        buckets = {}
        wrong_ids = defaultdict(list)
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
            else:
                wrong_ids[sid].append(ans['question_id'])
        rows = []
        for skill_id, data in buckets.items():
            meta = skill_map[skill_id]
            score = data['correct'] / data['total'] if data['total'] else 0
            wrong = data['total'] - data['correct']
            if score < 0.5:
                needed = 12
            elif score < 0.8:
                needed = 8
            elif wrong > 0:
                needed = 4
            else:
                needed = 2
            rows.append({
                'skill_id': skill_id,
                'skill_title': meta['skill_title'],
                'chapter_id': meta['chapter_id'],
                'chapter_title': meta['chapter_title'],
                'score': round(score, 3),
                'percent': int(round(score * 100)),
                'label': 'ضعیف' if score < 0.5 else ('متوسط' if score < 0.8 else 'قوی'),
                'needed_practice': needed,
                'wrong': wrong,
                'total': data['total'],
                'wrong_ids': wrong_ids.get(skill_id, []),
            })
        rows.sort(key=lambda x: (x['score'], -x['wrong']))
        return rows

    @classmethod
    def weak_skills_from_exam(cls, student_id, chapter_id=None):
        return [
            row for row in cls.skill_stats_from_exam(student_id, chapter_id=chapter_id)
            if row['score'] < 0.8 or row['wrong'] > 0
        ]

    @classmethod
    def chapters_overview(cls, student_id):
        if not cls.has_exam(student_id):
            return {'locked': True, 'chapters': []}
        examined = cls.examined_chapter_ids(student_id)
        if not examined:
            return {'locked': False, 'chapters': []}
        stats = cls.skill_stats_from_exam(student_id)
        by_chapter = defaultdict(list)
        for row in stats:
            by_chapter[row['chapter_id']].append(row)
        curriculum = Mastery.curriculum()['chapters']
        chapters = []
        for ch in curriculum:
            if ch['id'] not in examined:
                continue
            items = by_chapter.get(ch['id'], [])
            weak_items = [i for i in items if i['score'] < 0.8 or i['wrong'] > 0]
            if items:
                avg = int(round(sum(i['percent'] for i in items) / len(items)))
            else:
                avg = 100
            focus = weak_items or items
            practice_count = sum(min(i['needed_practice'], 8) for i in focus) if focus else 4
            if weak_items:
                label = 'ضعیف' if avg < 50 else 'متوسط'
            else:
                label = 'قوی'
            chapters.append({
                'id': ch['id'],
                'title': ch['title'],
                'order': ch['order'],
                'weak_count': len(weak_items),
                'avg_percent': avg,
                'practice_count': practice_count,
                'skills': weak_items or items,
                'label': label,
            })
        chapters.sort(key=lambda x: x['order'])
        return {'locked': False, 'chapters': chapters}

    @classmethod
    def _pick_for_skill(cls, pool, needed, wrong_ids, avoid_ids):
        if not pool or needed <= 0:
            return []
        wrong_set = set(wrong_ids or [])
        fresh = [q for q in pool if q['id'] not in avoid_ids]
        prefer = [q for q in fresh if q['id'] in wrong_set]
        other = [q for q in fresh if q['id'] not in wrong_set]
        if not fresh:
            fresh = list(pool)
            prefer = [q for q in fresh if q['id'] in wrong_set]
            other = [q for q in fresh if q['id'] not in wrong_set]
        chosen = []
        seen_texts = set()
        for group in (prefer, other):
            for q in pick_unique(group, len(group)):
                key = q['text'].strip()
                if key in seen_texts:
                    continue
                chosen.append(q)
                seen_texts.add(key)
                if len(chosen) >= needed:
                    return chosen
        return chosen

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
        if chapter_id and chapter_id not in cls.examined_chapter_ids(student_id):
            return {
                'locked': False,
                'items': [],
                'total_questions': 0,
                'questions': [],
                'message': 'اول آزمون این فصل را بده تا تمرینش باز شود.',
                'chapter_id': chapter_id,
            }
        focus = cls.weak_skills_from_exam(student_id, chapter_id=chapter_id)
        if not focus:
            focus = cls.skill_stats_from_exam(student_id, chapter_id=chapter_id)
        if not focus:
            return {
                'locked': False,
                'items': [],
                'total_questions': 0,
                'questions': [],
                'message': 'برای این فصل هنوز دادهٔ آزمونی نیست.',
                'chapter_id': chapter_id,
            }
        if not chapter_id:
            focus = focus[:max_skills]
        exam_answers = cls.exam_answers(student_id)
        correct_ids = {a['question_id'] for a in exam_answers if a['correct']}
        by_skill = Diagnostic.by_skill()
        plan = []
        all_questions = []
        seen_ids = set()
        seen_texts = set()
        for row in focus:
            pool = by_skill.get(row['skill_id'], [])
            needed = min(row['needed_practice'], 10)
            avoid = correct_ids | seen_ids
            chosen = cls._pick_for_skill(pool, needed, row.get('wrong_ids'), avoid)
            clean = []
            for q in chosen:
                key = q['text'].strip()
                if q['id'] in seen_ids or key in seen_texts:
                    continue
                clean.append(q)
                seen_ids.add(q['id'])
                seen_texts.add(key)
            plan.append({
                'skill_id': row['skill_id'],
                'skill_title': row['skill_title'],
                'chapter_id': row['chapter_id'],
                'chapter_title': row['chapter_title'],
                'score': row['score'],
                'percent': row['percent'],
                'label': row['label'],
                'count': len(clean),
                'wrong': row['wrong'],
                'questions': clean,
            })
            all_questions.extend(clean)
        total = sum(p['count'] for p in plan)
        title = plan[0]['chapter_title'] if chapter_id and plan else 'چند فصل'
        return {
            'locked': False,
            'items': plan,
            'total_questions': total,
            'questions': all_questions,
            'chapter_id': chapter_id,
            'message': f'تمرین فصل {title}: {total} سؤال با تمرکز روی مباحث ضعیف',
        }

    @classmethod
    def today_pack(cls, student_id, limit=10, chapter_id=None):
        plan = cls.build(student_id, chapter_id=chapter_id)
        if plan.get('locked'):
            return {'locked': True, 'questions': [], 'count': 0, 'plan': plan}
        items = plan.get('items') or []
        if not items:
            return {
                'locked': False,
                'questions': [],
                'count': 0,
                'plan': plan,
                'chapter_id': chapter_id,
            }
        weights = []
        for row in items:
            if row['wrong'] > 0 or row['score'] < 0.8:
                weights.append(max(2, row['wrong'] * 3 + (4 if row['score'] < 0.5 else 2)))
            else:
                weights.append(1)
        total_w = sum(weights) or 1
        selected = []
        seen_ids = set()
        seen_texts = set()
        remain = limit
        for i, row in enumerate(items):
            left_skills = len(items) - i - 1
            if i == len(items) - 1:
                share = remain
            else:
                share = max(1 if weights[i] > 1 else 0, round(limit * weights[i] / total_w))
                share = min(share, max(0, remain - left_skills))
            share = min(share, remain, len(row['questions']))
            picked = 0
            for q in row['questions']:
                if picked >= share:
                    break
                key = q['text'].strip()
                if q['id'] in seen_ids or key in seen_texts:
                    continue
                selected.append(q)
                seen_ids.add(q['id'])
                seen_texts.add(key)
                picked += 1
                remain -= 1
            if remain <= 0:
                break
        if remain > 0:
            for row in items:
                for q in row['questions']:
                    key = q['text'].strip()
                    if q['id'] in seen_ids or key in seen_texts:
                        continue
                    selected.append(q)
                    seen_ids.add(q['id'])
                    seen_texts.add(key)
                    remain -= 1
                    if remain <= 0:
                        break
                if remain <= 0:
                    break
        return {
            'locked': False,
            'questions': selected[:limit],
            'count': len(selected[:limit]),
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
