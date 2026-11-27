import sqlite3
import os
from contextlib import contextmanager

DB_PATH = os.environ.get("DB_PATH", os.path.join(os.path.dirname(__file__), "academic_assistant.db"))

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@contextmanager
def get_db():
    conn = get_db_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db():
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Documents Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                file_size_kb REAL NOT NULL,
                file_path TEXT,
                upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'uploaded',
                description TEXT
            )
        """)

        # Quizzes Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS quizzes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                topic TEXT NOT NULL,
                difficulty TEXT DEFAULT 'Medium',
                total_questions INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Quiz Questions Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS quiz_questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                quiz_id INTEGER NOT NULL,
                question_text TEXT NOT NULL,
                option_a TEXT NOT NULL,
                option_b TEXT NOT NULL,
                option_c TEXT NOT NULL,
                option_d TEXT NOT NULL,
                correct_option TEXT NOT NULL,
                explanation TEXT,
                FOREIGN KEY (quiz_id) REFERENCES quizzes(id) ON DELETE CASCADE
            )
        """)

        # Quiz Attempts / History Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS quiz_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                quiz_id INTEGER NOT NULL,
                student_id TEXT NOT NULL,
                score INTEGER NOT NULL,
                total_questions INTEGER NOT NULL,
                percentage REAL NOT NULL,
                attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (quiz_id) REFERENCES quizzes(id)
            )
        """)

        # Tutor Chat Sessions Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Seed initial sample data if quizzes table is empty
        cursor.execute("SELECT COUNT(*) FROM quizzes")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO quizzes (title, topic, difficulty, total_questions)
                VALUES ('Python Basics Quiz', 'Python Programming', 'Beginner', 3)
            """)
            q_id = cursor.lastrowid
            
            cursor.execute("""
                INSERT INTO quiz_questions (quiz_id, question_text, option_a, option_b, option_c, option_d, correct_option, explanation)
                VALUES 
                (?, 'What is the correct file extension for Python files?', '.pyt', '.pt', '.py', '.python', 'C', '.py is the official Python script extension.'),
                (?, 'Which keyword is used to define a function in Python?', 'func', 'def', 'function', 'define', 'B', 'The def keyword begins a function definition in Python.'),
                (?, 'Which data structure is immutable in Python?', 'List', 'Dictionary', 'Set', 'Tuple', 'D', 'Tuples are immutable sequence types in Python.')
            """, (q_id, q_id, q_id))

            cursor.execute("""
                INSERT INTO documents (filename, file_size_kb, status, description)
                VALUES 
                ('Python Notes.pdf', 145.2, 'uploaded', 'Comprehensive notes on Python programming fundamentals.'),
                ('Data Structures.pdf', 289.4, 'uploaded', 'Overview of arrays, linked lists, trees, and graphs.')
            """)

            cursor.execute("""
                INSERT INTO quiz_attempts (quiz_id, student_id, score, total_questions, percentage)
                VALUES (?, 'student_1', 3, 3, 100.0)
            """, (q_id,))
