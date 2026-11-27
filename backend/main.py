import os
import shutil
from typing import List, Optional
from fastapi import FastAPI, HTTPException, status, UploadFile, File, Form, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from backend.database import init_db, get_db
from backend.schemas import (
    DocumentResponse,
    DocumentCreate,
    QuizResponse,
    QuizCreate,
    QuestionResponse,
    QuizSubmission,
    QuizAttemptResult,
    ChatMessageCreate,
    ChatMessageResponse,
    DashboardSummary
)

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize SQLite database on startup
    init_db()
    yield

app = FastAPI(
    title="AI Academic Assistant - Backend API",
    description="FastAPI Backend providing REST endpoints for document management, quiz engine, tutor messaging, and student analytics.",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for frontend clients
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Root & Health Endpoints ---
@app.get("/", tags=["Health"])
def root():
    return {
        "status": "online",
        "service": "AI Academic Assistant Backend",
        "version": "1.0.0",
        "docs_url": "/docs"
    }

@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}

# --- Dashboard Analytics ---
@app.get("/api/dashboard/stats", response_model=DashboardSummary, tags=["Dashboard"])
def get_dashboard_stats():
    """Retrieve aggregate statistics for the student dashboard."""
    with get_db() as conn:
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM documents")
        total_docs = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM quizzes")
        total_quizzes = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*), AVG(percentage) FROM quiz_attempts")
        attempts_row = cursor.fetchone()
        total_completed = attempts_row[0] or 0
        avg_score = round(attempts_row[1], 1) if attempts_row[1] is not None else 0.0

        return DashboardSummary(
            total_documents=total_docs,
            total_quizzes_available=total_quizzes,
            total_quizzes_completed=total_completed,
            average_score_percentage=avg_score
        )

# --- Document Endpoints ---
@app.get("/api/documents", response_model=List[DocumentResponse], tags=["Documents"])
def list_documents():
    """List all uploaded documents."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, filename, file_size_kb, upload_date, status, description FROM documents ORDER BY id DESC")
        rows = cursor.fetchall()
        return [
            DocumentResponse(
                id=r["id"],
                filename=r["filename"],
                file_size_kb=r["file_size_kb"],
                upload_date=str(r["upload_date"]),
                status=r["status"],
                description=r["description"]
            )
            for r in rows
        ]

@app.post("/api/documents/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED, tags=["Documents"])
async def upload_document(
    file: UploadFile = File(...),
    description: Optional[str] = Form(None)
):
    """Upload and record a PDF document."""
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are supported."
        )

    saved_path = os.path.join(UPLOAD_DIR, file.filename)
    try:
        content = await file.read()
        file_size_kb = round(len(content) / 1024.0, 2)
        if file_size_kb == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded file is empty."
            )

        with open(saved_path, "wb") as buffer:
            buffer.write(content)

        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO documents (filename, file_size_kb, file_path, status, description)
                VALUES (?, ?, ?, 'uploaded', ?)
            """, (file.filename, file_size_kb, saved_path, description))
            doc_id = cursor.lastrowid
            cursor.execute("SELECT id, filename, file_size_kb, upload_date, status, description FROM documents WHERE id = ?", (doc_id,))
            r = cursor.fetchone()

        return DocumentResponse(
            id=r["id"],
            filename=r["filename"],
            file_size_kb=r["file_size_kb"],
            upload_date=str(r["upload_date"]),
            status=r["status"],
            description=r["description"]
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Failed to save document: {str(e)}")

@app.delete("/api/documents/{doc_id}", tags=["Documents"])
def delete_document(doc_id: int):
    """Delete a document record and its physical file."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT file_path FROM documents WHERE id = ?", (doc_id,))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")

        file_path = row["file_path"]
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except OSError:
                pass

        cursor.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
    return {"message": "Document deleted successfully", "id": doc_id}

# --- Quiz Endpoints ---
@app.get("/api/quizzes", response_model=List[QuizResponse], tags=["Quizzes"])
def list_quizzes():
    """List all available quizzes."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, topic, difficulty, total_questions, created_at FROM quizzes ORDER BY id DESC")
        quizzes = cursor.fetchall()
        
        result = []
        for q in quizzes:
            result.append(
                QuizResponse(
                    id=q["id"],
                    title=q["title"],
                    topic=q["topic"],
                    difficulty=q["difficulty"],
                    total_questions=q["total_questions"],
                    created_at=str(q["created_at"])
                )
            )
        return result

@app.get("/api/quizzes/{quiz_id}", response_model=QuizResponse, tags=["Quizzes"])
def get_quiz_details(quiz_id: int):
    """Retrieve full details for a specific quiz, including its questions."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, topic, difficulty, total_questions, created_at FROM quizzes WHERE id = ?", (quiz_id,))
        q = cursor.fetchone()
        if not q:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found.")

        cursor.execute("""
            SELECT id, quiz_id, question_text, option_a, option_b, option_c, option_d, explanation
            FROM quiz_questions WHERE quiz_id = ?
        """, (quiz_id,))
        questions = cursor.fetchall()

        q_list = [
            QuestionResponse(
                id=q_row["id"],
                quiz_id=q_row["quiz_id"],
                question_text=q_row["question_text"],
                option_a=q_row["option_a"],
                option_b=q_row["option_b"],
                option_c=q_row["option_c"],
                option_d=q_row["option_d"],
                explanation=q_row["explanation"]
            )
            for q_row in questions
        ]

        return QuizResponse(
            id=q["id"],
            title=q["title"],
            topic=q["topic"],
            difficulty=q["difficulty"],
            total_questions=q["total_questions"],
            created_at=str(q["created_at"]),
            questions=q_list
        )

@app.post("/api/quizzes", response_model=QuizResponse, status_code=status.HTTP_201_CREATED, tags=["Quizzes"])
def create_quiz(quiz_in: QuizCreate):
    """Create a new quiz with its set of questions."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO quizzes (title, topic, difficulty, total_questions)
            VALUES (?, ?, ?, ?)
        """, (quiz_in.title, quiz_in.topic, quiz_in.difficulty, len(quiz_in.questions)))
        quiz_id = cursor.lastrowid

        for q in quiz_in.questions:
            cursor.execute("""
                INSERT INTO quiz_questions (quiz_id, question_text, option_a, option_b, option_c, option_d, correct_option, explanation)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                quiz_id,
                q.question_text,
                q.option_a,
                q.option_b,
                q.option_c,
                q.option_d,
                q.correct_option.upper(),
                q.explanation
            ))

        cursor.execute("SELECT id, title, topic, difficulty, total_questions, created_at FROM quizzes WHERE id = ?", (quiz_id,))
        created_q = cursor.fetchone()

    return QuizResponse(
        id=created_q["id"],
        title=created_q["title"],
        topic=created_q["topic"],
        difficulty=created_q["difficulty"],
        total_questions=created_q["total_questions"],
        created_at=str(created_q["created_at"])
    )

@app.post("/api/quizzes/{quiz_id}/submit", response_model=QuizAttemptResult, tags=["Quizzes"])
def submit_quiz_attempt(quiz_id: int, submission: QuizSubmission):
    """Validate answers for a quiz, compute the score, and record the attempt."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM quizzes WHERE id = ?", (quiz_id,))
        if not cursor.fetchone():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Quiz not found.")

        cursor.execute("SELECT id, correct_option FROM quiz_questions WHERE quiz_id = ?", (quiz_id,))
        questions = {row["id"]: row["correct_option"].upper() for row in cursor.fetchall()}

        if not questions:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Quiz has no questions.")

        score = 0
        for ans in submission.answers:
            correct = questions.get(ans.question_id)
            if correct and ans.selected_option.upper() == correct:
                score += 1

        total = len(questions)
        percentage = round((score / total) * 100.0, 1)

        cursor.execute("""
            INSERT INTO quiz_attempts (quiz_id, student_id, score, total_questions, percentage)
            VALUES (?, ?, ?, ?, ?)
        """, (quiz_id, submission.student_id, score, total, percentage))
        attempt_id = cursor.lastrowid

        cursor.execute("""
            SELECT id, quiz_id, student_id, score, total_questions, percentage, attempted_at
            FROM quiz_attempts WHERE id = ?
        """, (attempt_id,))
        attempt_row = cursor.fetchone()

        return QuizAttemptResult(
            id=attempt_row["id"],
            quiz_id=attempt_row["quiz_id"],
            student_id=attempt_row["student_id"],
            score=attempt_row["score"],
            total_questions=attempt_row["total_questions"],
            percentage=attempt_row["percentage"],
            attempted_at=str(attempt_row["attempted_at"])
        )

@app.get("/api/quizzes/attempts/history", response_model=List[QuizAttemptResult], tags=["Quizzes"])
def get_quiz_history(student_id: Optional[str] = None):
    """Get quiz attempt history for a student or all students."""
    with get_db() as conn:
        cursor = conn.cursor()
        if student_id:
            cursor.execute("""
                SELECT id, quiz_id, student_id, score, total_questions, percentage, attempted_at
                FROM quiz_attempts WHERE student_id = ? ORDER BY id DESC
            """, (student_id,))
        else:
            cursor.execute("""
                SELECT id, quiz_id, student_id, score, total_questions, percentage, attempted_at
                FROM quiz_attempts ORDER BY id DESC
            """)
        rows = cursor.fetchall()

        return [
            QuizAttemptResult(
                id=r["id"],
                quiz_id=r["quiz_id"],
                student_id=r["student_id"],
                score=r["score"],
                total_questions=r["total_questions"],
                percentage=r["percentage"],
                attempted_at=str(r["attempted_at"])
            )
            for r in rows
        ]

# --- Tutor Chat Endpoints ---
@app.get("/api/tutor/messages/{session_id}", response_model=List[ChatMessageResponse], tags=["Tutor"])
def get_session_messages(session_id: str):
    """Retrieve all messages for a given chat session."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, session_id, role, message, created_at
            FROM chat_messages WHERE session_id = ? ORDER BY id ASC
        """, (session_id,))
        rows = cursor.fetchall()

        return [
            ChatMessageResponse(
                id=r["id"],
                session_id=r["session_id"],
                role=r["role"],
                message=r["message"],
                created_at=str(r["created_at"])
            )
            for r in rows
        ]

@app.post("/api/tutor/messages", response_model=ChatMessageResponse, status_code=status.HTTP_201_CREATED, tags=["Tutor"])
def save_chat_message(msg: ChatMessageCreate):
    """Save a user or assistant tutor chat message to database history."""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO chat_messages (session_id, role, message)
            VALUES (?, ?, ?)
        """, (msg.session_id, msg.role, msg.message))
        msg_id = cursor.lastrowid

        cursor.execute("""
            SELECT id, session_id, role, message, created_at
            FROM chat_messages WHERE id = ?
        """, (msg_id,))
        r = cursor.fetchone()

        return ChatMessageResponse(
            id=r["id"],
            session_id=r["session_id"],
            role=r["role"],
            message=r["message"],
            created_at=str(r["created_at"])
        )
