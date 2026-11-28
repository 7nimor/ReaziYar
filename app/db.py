import os
import sqlite3

from app.helper import DB_PATH, load_json, now_str


SCHEMA = """
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    class_name TEXT DEFAULT 'ششم',
    created_at TEXT
);

CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    mode TEXT NOT NULL,
    chapter_id TEXT,
    started_at TEXT,
    finished_at TEXT,
    FOREIGN KEY(student_id) REFERENCES students(id)
);

CREATE TABLE IF NOT EXISTS answers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id INTEGER NOT NULL,
    student_id INTEGER NOT NULL,
    question_id TEXT NOT NULL,
    skill_id TEXT NOT NULL,
    chapter_id TEXT NOT NULL,
    user_answer TEXT,
    correct INTEGER NOT NULL,
    level TEXT,
    answered_at TEXT,
    FOREIGN KEY(session_id) REFERENCES sessions(id),
    FOREIGN KEY(student_id) REFERENCES students(id)
);

CREATE TABLE IF NOT EXISTS stars (
    student_id INTEGER PRIMARY KEY,
    total INTEGER DEFAULT 0,
    FOREIGN KEY(student_id) REFERENCES students(id)
);
"""


class Database:
    @classmethod
    def connect(cls):
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn

    @classmethod
    def init(cls):
        conn = cls.connect()
        conn.executescript(SCHEMA)
        conn.commit()
        count = conn.execute('SELECT COUNT(*) AS c FROM students').fetchone()['c']
        if count == 0:
            cls.seed_sample(conn)
        conn.close()

    @classmethod
    def seed_sample(cls, conn=None):
        close = False
        if conn is None:
            conn = cls.connect()
            close = True
        students = load_json('sample_students.json')
        s = students[0]
        cur = conn.execute(
            'INSERT INTO students(first_name, last_name, class_name, created_at) VALUES (?, ?, ?, ?)',
            (s['first_name'], s['last_name'], s.get('class_name', 'ششم'), now_str())
        )
        student_id = cur.lastrowid
        conn.execute('INSERT INTO stars(student_id, total) VALUES (?, ?)', (student_id, s.get('stars', 0)))
        for item in s.get('history', []):
            cur2 = conn.execute(
                'INSERT INTO sessions(student_id, mode, chapter_id, started_at, finished_at) VALUES (?, ?, ?, ?, ?)',
                (student_id, item.get('mode', 'diagnostic'), item.get('chapter_id'), item.get('started_at'), item.get('finished_at'))
            )
            session_id = cur2.lastrowid
            for ans in item.get('answers', []):
                conn.execute(
                    '''INSERT INTO answers(session_id, student_id, question_id, skill_id, chapter_id, user_answer, correct, level, answered_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                    (
                        session_id,
                        student_id,
                        ans['question_id'],
                        ans['skill_id'],
                        ans['chapter_id'],
                        ans.get('user_answer', ''),
                        1 if ans.get('correct') else 0,
                        ans.get('level', 'متوسط'),
                        ans.get('answered_at', now_str()),
                    )
                )
        conn.commit()
        if close:
            conn.close()

