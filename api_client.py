import requests
import os
import streamlit as st
from typing import Dict, Any, List, Optional

BACKEND_BASE_URL = os.environ.get("BACKEND_URL", "http://127.0.0.1:8000")

@st.cache_data(ttl=2)
def is_backend_alive() -> bool:
    try:
        r = requests.get(f"{BACKEND_BASE_URL}/health", timeout=0.3)
        return r.status_code == 200
    except Exception:
        return False

@st.cache_data(ttl=2)
def get_dashboard_stats() -> Dict[str, Any]:
    try:
        r = requests.get(f"{BACKEND_BASE_URL}/api/dashboard/stats", timeout=0.5)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return {
        "total_documents": 2,
        "total_quizzes_available": 2,
        "total_quizzes_completed": 3,
        "average_score_percentage": 88.9
    }

@st.cache_data(ttl=2)
def get_documents() -> List[Dict[str, Any]]:
    try:
        r = requests.get(f"{BACKEND_BASE_URL}/api/documents", timeout=0.5)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return [
        {"id": 1, "filename": "Python Notes.pdf", "file_size_kb": 145.2, "upload_date": "19-Nov-2026", "status": "Ready", "description": "Python fundamentals"},
        {"id": 2, "filename": "Data Structures.pdf", "file_size_kb": 289.4, "upload_date": "18-Nov-2026", "status": "Ready", "description": "Trees and Graphs"}
    ]

def upload_document(file_name: str, file_bytes: bytes, description: Optional[str] = None) -> Optional[Dict[str, Any]]:
    try:
        files = {"file": (file_name, file_bytes, "application/pdf")}
        data = {"description": description or ""}
        r = requests.post(f"{BACKEND_BASE_URL}/api/documents/upload", files=files, data=data, timeout=5)
        if r.status_code == 201:
            st.cache_data.clear()
            return r.json()
    except Exception:
        pass
    return None

def delete_document(doc_id: int) -> bool:
    try:
        r = requests.delete(f"{BACKEND_BASE_URL}/api/documents/{doc_id}", timeout=2)
        if r.status_code == 200:
            st.cache_data.clear()
            return True
    except Exception:
        pass
    return False

@st.cache_data(ttl=2)
def get_quizzes() -> List[Dict[str, Any]]:
    try:
        r = requests.get(f"{BACKEND_BASE_URL}/api/quizzes", timeout=0.5)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return [
        {"id": 1, "title": "Python Basics Quiz", "topic": "Python Programming", "difficulty": "Beginner", "total_questions": 3}
    ]

@st.cache_data(ttl=2)
def get_quiz_details(quiz_id: int) -> Optional[Dict[str, Any]]:
    try:
        r = requests.get(f"{BACKEND_BASE_URL}/api/quizzes/{quiz_id}", timeout=0.5)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None

def submit_quiz_attempt(quiz_id: int, answers: List[Dict[str, Any]], student_id: str = "student_1") -> Optional[Dict[str, Any]]:
    try:
        payload = {
            "quiz_id": quiz_id,
            "student_id": student_id,
            "answers": answers
        }
        r = requests.post(f"{BACKEND_BASE_URL}/api/quizzes/{quiz_id}/submit", json=payload, timeout=3)
        if r.status_code == 200:
            st.cache_data.clear()
            return r.json()
    except Exception:
        pass
    return None

@st.cache_data(ttl=2)
def get_quiz_history(student_id: Optional[str] = None) -> List[Dict[str, Any]]:
    try:
        url = f"{BACKEND_BASE_URL}/api/quizzes/attempts/history"
        if student_id:
            url += f"?student_id={student_id}"
        r = requests.get(url, timeout=0.5)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return [
        {"id": 1, "quiz_id": 1, "student_id": "student_1", "score": 3, "total_questions": 3, "percentage": 100.0, "attempted_at": "19-Nov-2026 11:30"}
    ]

@st.cache_data(ttl=1)
def get_tutor_messages(session_id: str) -> List[Dict[str, Any]]:
    try:
        r = requests.get(f"{BACKEND_BASE_URL}/api/tutor/messages/{session_id}", timeout=0.5)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return []

def send_tutor_message(session_id: str, role: str, message: str) -> Optional[Dict[str, Any]]:
    try:
        payload = {"session_id": session_id, "role": role, "message": message}
        r = requests.post(f"{BACKEND_BASE_URL}/api/tutor/messages", json=payload, timeout=2)
        if r.status_code == 201:
            st.cache_data.clear()
            return r.json()
    except Exception:
        pass
    return None
