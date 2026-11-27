import os
import pytest
from fastapi.testclient import TestClient

# Set a test database path before loading backend modules
os.environ["DB_PATH"] = os.path.join(os.path.dirname(__file__), "test_academic.db")

from backend.main import app
from backend.database import init_db

@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    test_db = os.environ["DB_PATH"]
    if os.path.exists(test_db):
        os.remove(test_db)
    init_db()
    yield
    if os.path.exists(test_db):
        try:
            os.remove(test_db)
        except OSError:
            pass

@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c

def test_root_and_health(client):
    r_root = client.get("/")
    assert r_root.status_code == 200
    assert r_root.json()["status"] == "online"

    r_health = client.get("/health")
    assert r_health.status_code == 200
    assert r_health.json()["status"] == "healthy"

def test_dashboard_stats(client):
    res = client.get("/api/dashboard/stats")
    assert res.status_code == 200
    data = res.json()
    assert "total_documents" in data
    assert "total_quizzes_available" in data
    assert "total_quizzes_completed" in data
    assert "average_score_percentage" in data
    assert data["total_quizzes_available"] >= 1

def test_list_and_upload_documents(client, tmp_path):
    # Test listing documents (seeded documents)
    res = client.get("/api/documents")
    assert res.status_code == 200
    docs = res.json()
    assert len(docs) >= 2

    # Test uploading a new PDF document
    dummy_pdf_content = b"%PDF-1.4 sample pdf content for testing academic assistant"
    files = {"file": ("test_math_notes.pdf", dummy_pdf_content, "application/pdf")}
    data = {"description": "Sample Math Notes for testing"}
    
    upload_res = client.post("/api/documents/upload", files=files, data=data)
    assert upload_res.status_code == 201
    uploaded_doc = upload_res.json()
    assert uploaded_doc["filename"] == "test_math_notes.pdf"
    assert uploaded_doc["status"] == "uploaded"
    assert uploaded_doc["id"] is not None

    # Test reject invalid file type
    txt_files = {"file": ("notes.txt", b"plain text", "text/plain")}
    bad_res = client.post("/api/documents/upload", files=txt_files)
    assert bad_res.status_code == 400

    # Delete the uploaded document
    del_res = client.delete(f"/api/documents/{uploaded_doc['id']}")
    assert del_res.status_code == 200
    assert del_res.json()["message"] == "Document deleted successfully"

def test_quiz_crud_and_submission(client):
    # List quizzes
    res = client.get("/api/quizzes")
    assert res.status_code == 200
    quizzes = res.json()
    assert len(quizzes) >= 1
    quiz_id = quizzes[0]["id"]

    # Get quiz details
    q_res = client.get(f"/api/quizzes/{quiz_id}")
    assert q_res.status_code == 200
    q_data = q_res.json()
    assert "questions" in q_data
    assert len(q_data["questions"]) == 3

    # Submit quiz answers
    submission_data = {
        "quiz_id": quiz_id,
        "student_id": "test_student",
        "answers": [
            {"question_id": q_data["questions"][0]["id"], "selected_option": "C"},
            {"question_id": q_data["questions"][1]["id"], "selected_option": "B"},
            {"question_id": q_data["questions"][2]["id"], "selected_option": "D"}
        ]
    }
    sub_res = client.post(f"/api/quizzes/{quiz_id}/submit", json=submission_data)
    assert sub_res.status_code == 200
    sub_result = sub_res.json()
    assert sub_result["score"] == 3
    assert sub_result["percentage"] == 100.0

    # Retrieve history
    hist_res = client.get("/api/quizzes/attempts/history?student_id=test_student")
    assert hist_res.status_code == 200
    history = hist_res.json()
    assert len(history) >= 1
    assert history[0]["student_id"] == "test_student"

def test_tutor_chat_endpoints(client):
    session_id = "test_session_101"
    
    # Send user message
    msg_user = {
        "session_id": session_id,
        "role": "user",
        "message": "Can you explain recursion?"
    }
    r1 = client.post("/api/tutor/messages", json=msg_user)
    assert r1.status_code == 201

    # Send assistant response
    msg_bot = {
        "session_id": session_id,
        "role": "assistant",
        "message": "Recursion is a programming technique where a function calls itself."
    }
    r2 = client.post("/api/tutor/messages", json=msg_bot)
    assert r2.status_code == 201

    # Fetch messages
    r_fetch = client.get(f"/api/tutor/messages/{session_id}")
    assert r_fetch.status_code == 200
    msgs = r_fetch.json()
    assert len(msgs) == 2
    assert msgs[0]["role"] == "user"
    assert msgs[1]["role"] == "assistant"
