# AI Academic Assistant - Component Execution & Architecture Guide

This repository contains independent implementations of the **FastAPI Backend** and the **Streamlit Frontend**. In accordance with the system design requirements, both tiers are decoupled and can be run and tested independently.

---

## 📁 Project Structure

```text
AI_Academic_Assistant/
│
├── app.py                      # Streamlit Home Page & navigation entry point
├── requirements.txt            # Project dependencies
├── css/
│   └── style.css               # Styling rules for Streamlit application
├── pages/
│   ├── 1_Dashboard.py          # Student Analytics & Metrics Dashboard
│   ├── 2_Documents.py          # PDF Document Upload & History
│   ├── 3_AI_Tutor.py           # Document-grounded AI Tutor interface (independent prototype)
│   ├── 4_Quizzes.py            # Practice Quiz & MCQ Assessment interface
│   └── 5_Quiz_History.py       # Historical Assessment Performance Tracking
│
├── backend/
│   ├── __init__.py
│   ├── database.py             # SQLite connection manager, schema initialization & seed data
│   ├── schemas.py              # Pydantic models for validation & OpenAPI schemas
│   ├── main.py                 # FastAPI application and REST API endpoints
│   └── uploads/                # Storage directory for uploaded PDF documents
│
└── tests/
    ├── test_backend_unittest.py # Independent test suite for backend endpoints
    └── test_backend.py          # Pytest test suite
```

---

## ⚙️ 1. Backend Service (FastAPI + SQLite)

### Key Features
- **SQLite Database** (`academic_assistant.db`):
  - `documents`: Stores file metadata (filename, size, file path, upload timestamp, status).
  - `quizzes`: Stores assessment modules, topics, and difficulty levels.
  - `quiz_questions`: Stores MCQs with options (A, B, C, D), correct option, and explanations.
  - `quiz_attempts`: Tracks student submission scores, total questions, percentages, and timestamps.
  - `chat_messages`: Stores conversational sessions for the AI Tutor.
- **Pydantic Validation**: Request validation and schema enforcement for all endpoints.
- **Interactive Swagger/OpenAPI Documentation**: Automatically generated at `/docs`.

### API Endpoints
| HTTP Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | API status and root greeting |
| `GET` | `/health` | Service health check |
| `GET` | `/api/dashboard/stats` | Aggregate dashboard statistics (documents, quizzes, scores) |
| `GET` | `/api/documents` | List uploaded PDF documents |
| `POST` | `/api/documents/upload` | Upload a PDF file with file size and type validation |
| `DELETE` | `/api/documents/{doc_id}` | Delete a document and its stored physical file |
| `GET` | `/api/quizzes` | List available practice quizzes |
| `GET` | `/api/quizzes/{quiz_id}` | Fetch quiz details along with questions and options |
| `POST` | `/api/quizzes` | Create a new quiz with custom MCQs |
| `POST` | `/api/quizzes/{quiz_id}/submit` | Submit answers, calculate score, and record attempt |
| `GET` | `/api/quizzes/attempts/history` | Retrieve past quiz attempt records |
| `GET` | `/api/tutor/messages/{session_id}` | Fetch chat message history for a tutor session |
| `POST` | `/api/tutor/messages` | Append a new chat message to a tutor session |

### How to Run the Backend
From the root workspace directory, start the Uvicorn server:
```bash
uvicorn backend.main:app --reload --port 8000
```
- Open your browser to view the interactive Swagger UI: **http://127.0.0.1:8000/docs**
- Alternative OpenAPI Redoc: **http://127.0.0.1:8000/redoc**

### How to Test the Backend Independently
Run the automated test suite verifying all endpoints, validations, and database interactions:
```bash
python -m unittest tests/test_backend_unittest.py -v
```

---

## 💻 2. Frontend Application (Streamlit)

### Key Features
- **Multi-page Application**:
  1. `Home` ([app.py](file:///c:/Users/S%20Mohanadeep/OneDrive/Desktop/AI_Academic_Assistant/app.py)): Overview, platform highlights, quick metrics, and module access.
  2. `Dashboard` ([1_Dashboard.py](file:///c:/Users/S%20Mohanadeep/OneDrive/Desktop/AI_Academic_Assistant/pages/1_Dashboard.py)): Student performance statistics and recent learning activity.
  3. `Documents` ([2_Documents.py](file:///c:/Users/S%20Mohanadeep/OneDrive/Desktop/AI_Academic_Assistant/pages/2_Documents.py)): PDF file uploader with validation and local history tracking.
  4. `AI Tutor` ([3_AI_Tutor.py](file:///c:/Users/S%20Mohanadeep/OneDrive/Desktop/AI_Academic_Assistant/pages/3_AI_Tutor.py)): Conversational chat interface with reference material selection and simulated document tutoring.
  5. `Quizzes` ([4_Quizzes.py](file:///c:/Users/S%20Mohanadeep/OneDrive/Desktop/AI_Academic_Assistant/pages/4_Quizzes.py)): Interactive MCQ assessment taking, instant grading, and answer explanations.
  6. `Quiz History` ([5_Quiz_History.py](file:///c:/Users/S%20Mohanadeep/OneDrive/Desktop/AI_Academic_Assistant/pages/5_Quiz_History.py)): Performance tracker displaying score cards and dates.
- **Custom Styling**: Premium blue academic aesthetic configured in `css/style.css`.
- **Decoupled Prototype**: Built with local sample data and session state; ready for backend wiring in the subsequent integration phase.

### How to Run the Frontend
Run the Streamlit application independently:
```bash
streamlit run app.py
```
Access the application in your browser at: **http://localhost:8501**
