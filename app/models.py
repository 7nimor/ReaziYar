from app.db import Database
from app.helper import now_str


class Student:
    @classmethod
    def all(cls):
        conn = Database.connect()
        rows = conn.execute('SELECT * FROM students ORDER BY id').fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @classmethod
    def get(cls, student_id):
        conn = Database.connect()
        row = conn.execute('SELECT * FROM students WHERE id=?', (student_id,)).fetchone()
        conn.close()
        return dict(row) if row else None

    @classmethod
    def owner(cls):
        students = cls.all()
        if not students:
            return None
        return students[0]

    @classmethod
    def ensure_owner(cls):
        owner = cls.owner()
        if owner:
            return owner['id']
        return cls.create('کاربر', 'ریاضی‌یار')

    @classmethod
    def create(cls, first_name, last_name, class_name='ششم'):
        conn = Database.connect()
        cur = conn.execute(
            'INSERT INTO students(first_name, last_name, class_name, created_at) VALUES (?, ?, ?, ?)',
            (first_name, last_name, class_name, now_str())
        )
        student_id = cur.lastrowid
        conn.execute('INSERT INTO stars(student_id, total) VALUES (?, 0)', (student_id,))
        conn.commit()
        conn.close()
        return student_id

    @classmethod
    def update(cls, student_id, first_name, last_name, class_name='ششم'):
        conn = Database.connect()
        conn.execute(
            'UPDATE students SET first_name=?, last_name=?, class_name=? WHERE id=?',
            (first_name, last_name, class_name, student_id)
        )
        conn.commit()
        conn.close()

    @classmethod
    def full_name(cls, student):
        first = (student.get('first_name') or '').strip()
        last = (student.get('last_name') or '').strip()
        return f'{first} {last}'.strip() or 'دانش‌آموز'

    @classmethod
    def needs_welcome(cls, student=None):
        student = student or cls.owner()
        if not student:
            return True
        first = (student.get('first_name') or '').strip()
        last = (student.get('last_name') or '').strip()
        if not first or not last:
            return True
        if first in ('دانش‌آموز', 'کاربر'):
            return True
        return False


class Session:
    @classmethod
    def create(cls, student_id, mode, chapter_id=None):
        conn = Database.connect()
        cur = conn.execute(
            'INSERT INTO sessions(student_id, mode, chapter_id, started_at, finished_at) VALUES (?, ?, ?, ?, ?)',
            (student_id, mode, chapter_id, now_str(), None)
        )
        session_id = cur.lastrowid
        conn.commit()
        conn.close()
        return session_id

    @classmethod
    def finish(cls, session_id):
        conn = Database.connect()
        conn.execute('UPDATE sessions SET finished_at=? WHERE id=?', (now_str(), session_id))
        conn.commit()
        conn.close()


class Answer:
    @classmethod
    def add(cls, session_id, student_id, question, user_answer, correct):
        conn = Database.connect()
        conn.execute(
            '''INSERT INTO answers(session_id, student_id, question_id, skill_id, chapter_id, user_answer, correct, level, answered_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (
                session_id,
                student_id,
                question['id'],
                question['skill_id'],
                question['chapter_id'],
                str(user_answer),
                1 if correct else 0,
                question.get('level', 'متوسط'),
                now_str(),
            )
        )
        conn.commit()
        conn.close()

    @classmethod
    def by_student(cls, student_id):
        conn = Database.connect()
        rows = conn.execute(
            'SELECT * FROM answers WHERE student_id=? ORDER BY answered_at',
            (student_id,)
        ).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    @classmethod
    def all(cls):
        conn = Database.connect()
        rows = conn.execute('SELECT * FROM answers ORDER BY answered_at').fetchall()
        conn.close()
        return [dict(r) for r in rows]


class Star:
    @classmethod
    def get(cls, student_id):
        conn = Database.connect()
        row = conn.execute('SELECT total FROM stars WHERE student_id=?', (student_id,)).fetchone()
        conn.close()
        return row['total'] if row else 0

    @classmethod
    def add(cls, student_id, amount=1):
        conn = Database.connect()
        conn.execute('UPDATE stars SET total = total + ? WHERE student_id=?', (amount, student_id))
        conn.commit()
        total = conn.execute('SELECT total FROM stars WHERE student_id=?', (student_id,)).fetchone()['total']
        conn.close()
        return total
