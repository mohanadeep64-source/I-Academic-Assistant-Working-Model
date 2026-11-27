import os
import unittest
from fastapi.testclient import TestClient

# Set a test database path before loading backend modules
TEST_DB = os.path.join(os.path.dirname(__file__), "test_academic.db")
os.environ["DB_PATH"] = TEST_DB

from backend.main import app
from backend.database import init_db

class TestBackendEndpoints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if os.path.exists(TEST_DB):
            os.remove(TEST_DB)
        init_db()
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        if os.path.exists(TEST_DB):
            try:
                os.remove(TEST_DB)
            except OSError:
                pass

    def test_01_root_and_health(self):
        r_root = self.client.get("/")
        self.assertEqual(r_root.status_code, 200)
        self.assertEqual(r_root.json()["status"], "online")

        r_health = self.client.get("/health")
        self.assertEqual(r_health.status_code, 200)
        self.assertEqual(r_health.json()["status"], "healthy")

    def test_02_dashboard_stats(self):
        res = self.client.get("/api/dashboard/stats")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("total_documents", data)
        self.assertIn("total_quizzes_available", data)
        self.assertIn("total_quizzes_completed", data)
        self.assertIn("average_score_percentage", data)
        self.assertGreaterEqual(data["total_quizzes_available"], 1)

    def test_03_list_and_upload_documents(self):
        # Seeded documents
        res = self.client.get("/api/documents")
        self.assertEqual(res.status_code, 200)
        docs = res.json()
        self.assertGreaterEqual(len(docs), 2)

        # Upload a PDF
        dummy_pdf = b"%PDF-1.4 test document content"
        files = {"file": ("test_physics.pdf", dummy_pdf, "application/pdf")}
        data = {"description": "Physics Chapter 1 notes"}
        up_res = self.client.post("/api/documents/upload", files=files, data=data)
        self.assertEqual(up_res.status_code, 201)
        doc = up_res.json()
        self.assertEqual(doc["filename"], "test_physics.pdf")
        self.assertEqual(doc["status"], "uploaded")

        # Bad file type rejection
        bad_files = {"file": ("notes.txt", b"text", "text/plain")}
        bad_res = self.client.post("/api/documents/upload", files=bad_files)
        self.assertEqual(bad_res.status_code, 400)

        # Delete document
        del_res = self.client.delete(f"/api/documents/{doc['id']}")
        self.assertEqual(del_res.status_code, 200)
        self.assertEqual(del_res.json()["message"], "Document deleted successfully")

    def test_04_quiz_flow(self):
        # List quizzes
        res = self.client.get("/api/quizzes")
        self.assertEqual(res.status_code, 200)
        quizzes = res.json()
        self.assertGreaterEqual(len(quizzes), 1)
        quiz_id = quizzes[0]["id"]

        # Get details
        q_res = self.client.get(f"/api/quizzes/{quiz_id}")
        self.assertEqual(q_res.status_code, 200)
        q_data = q_res.json()
        self.assertEqual(len(q_data["questions"]), 3)

        # Submit answers
        submission = {
            "quiz_id": quiz_id,
            "student_id": "student_test",
            "answers": [
                {"question_id": q_data["questions"][0]["id"], "selected_option": "C"},
                {"question_id": q_data["questions"][1]["id"], "selected_option": "B"},
                {"question_id": q_data["questions"][2]["id"], "selected_option": "D"}
            ]
        }
        sub_res = self.client.post(f"/api/quizzes/{quiz_id}/submit", json=submission)
        self.assertEqual(sub_res.status_code, 200)
        sub_json = sub_res.json()
        self.assertEqual(sub_json["score"], 3)
        self.assertEqual(sub_json["percentage"], 100.0)

        # History check
        hist_res = self.client.get("/api/quizzes/attempts/history?student_id=student_test")
        self.assertEqual(hist_res.status_code, 200)
        history = hist_res.json()
        self.assertGreaterEqual(len(history), 1)

    def test_05_tutor_messages(self):
        sess_id = "unit_test_session"
        m1 = {"session_id": sess_id, "role": "user", "message": "Explain binary search"}
        r1 = self.client.post("/api/tutor/messages", json=m1)
        self.assertEqual(r1.status_code, 201)

        m2 = {"session_id": sess_id, "role": "assistant", "message": "Binary search has O(log n) complexity."}
        r2 = self.client.post("/api/tutor/messages", json=m2)
        self.assertEqual(r2.status_code, 201)

        hist = self.client.get(f"/api/tutor/messages/{sess_id}")
        self.assertEqual(hist.status_code, 200)
        self.assertEqual(len(hist.json()), 2)

if __name__ == "__main__":
    unittest.main()
