from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

# --- Document Schemas ---
class DocumentCreate(BaseModel):
    filename: str = Field(..., min_length=1, max_length=255, description="Name of the PDF file")
    file_size_kb: float = Field(..., gt=0, description="Size of file in kilobytes")
    description: Optional[str] = Field(None, description="Optional brief description of the document")

class DocumentResponse(BaseModel):
    id: int
    filename: str
    file_size_kb: float
    upload_date: str
    status: str
    description: Optional[str] = None

# --- Quiz Schemas ---
class QuestionOption(BaseModel):
    option_a: str
    option_b: str
    option_c: str
    option_d: str

class QuestionCreate(BaseModel):
    question_text: str = Field(..., min_length=3)
    option_a: str = Field(..., min_length=1)
    option_b: str = Field(..., min_length=1)
    option_c: str = Field(..., min_length=1)
    option_d: str = Field(..., min_length=1)
    correct_option: str = Field(..., pattern="^[A-Da-d]$", description="Must be A, B, C, or D")
    explanation: Optional[str] = None

class QuestionResponse(BaseModel):
    id: int
    quiz_id: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    explanation: Optional[str] = None

class QuizCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    topic: str = Field(..., min_length=2, max_length=100)
    difficulty: str = Field(default="Medium")
    questions: List[QuestionCreate] = Field(..., min_items=1)

class QuizResponse(BaseModel):
    id: int
    title: str
    topic: str
    difficulty: str
    total_questions: int
    created_at: str
    questions: Optional[List[QuestionResponse]] = None

class QuizSubmitAnswer(BaseModel):
    question_id: int
    selected_option: str = Field(..., pattern="^[A-Da-d]$")

class QuizSubmission(BaseModel):
    quiz_id: int
    student_id: str = Field(default="student_1")
    answers: List[QuizSubmitAnswer]

class QuizAttemptResult(BaseModel):
    id: int
    quiz_id: int
    student_id: str
    score: int
    total_questions: int
    percentage: float
    attempted_at: str

# --- Tutor Chat Schemas ---
class ChatMessageCreate(BaseModel):
    session_id: str = Field(..., min_length=1)
    role: str = Field(..., pattern="^(user|assistant|system)$")
    message: str = Field(..., min_length=1)

class ChatMessageResponse(BaseModel):
    id: int
    session_id: str
    role: str
    message: str
    created_at: str

# --- Dashboard Summary Schema ---
class DashboardSummary(BaseModel):
    total_documents: int
    total_quizzes_available: int
    total_quizzes_completed: int
    average_score_percentage: float
