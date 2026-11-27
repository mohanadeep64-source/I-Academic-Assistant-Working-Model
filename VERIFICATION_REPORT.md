# Independent Component Verification Report: AI Academic Assistant

**Date:** 27-Nov-2026  
**Status:** Verification Passed (Both Backend and Frontend independently validated)  
**Security / Secret Leakage:** None (No keys, tokens, or credentials exposed)

---

## 1. Project Folder Structure

```text
c:\Users\S Mohanadeep\OneDrive\Desktop\AI_Academic_Assistant\
│
├── app.py                          # Streamlit Main Hub & Navigation Screen
├── api_client.py                   # Decoupled HTTP API client with cache & fallback
├── requirements.txt                # Production and development dependencies
├── README.md                       # Architecture & execution guide
├── run_servers.bat                 # Dual-service desktop launcher
├── run_backend.bat                 # Independent FastAPI backend launcher
├── run_frontend.bat                # Independent Streamlit frontend launcher
│
├── css/
│   └── style.css                   # Custom high-contrast academic theme & card styling
│
├── pages/
│   ├── 1_Dashboard.py              # Screen 1: Student Performance & Analytics Dashboard
│   ├── 2_Documents.py              # Screen 2: PDF Document Vault & Management
│   ├── 3_AI_Tutor.py               # Screen 3: Document-grounded Tutor Chat Interface
│   ├── 4_Quizzes.py                # Screen 4: Interactive MCQ Quiz & Assessment
│   └── 5_Quiz_History.py           # Screen 5: Historical Scores & Log Table
│
├── backend/
│   ├── __init__.py                 # Package marker
│   ├── main.py                     # FastAPI application instance & REST endpoints
│   ├── database.py                 # SQLite connection manager, table DDL & seeding
│   ├── schemas.py                  # Pydantic validation models & OpenAPI schemas
│   ├── academic_assistant.db       # Active SQLite database file
│   └── uploads/                    # Local file vault for uploaded PDFs
│
└── tests/
    ├── test_backend_unittest.py     # Independent unittest test suite for API & DB
    └── test_backend.py              # Pytest test suite definition
```

---

## 2. Execution Commands

### A. FastAPI Backend (Standalone)
```powershell
# From project root:
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```
- **Service Root:** `http://127.0.0.1:8000/`
- **Interactive Swagger Docs:** `http://127.0.0.1:8000/docs`
- **OpenAPI Schema Definition:** `http://127.0.0.1:8000/openapi.json`
- **Alternative Redoc:** `http://127.0.0.1:8000/redoc`

### B. Streamlit Frontend (Standalone)
```powershell
# From project root:
.\.venv\Scripts\python.exe -m streamlit run app.py --server.port 8501
```
- **Application URL:** `http://localhost:8501/`

---

## 3. Required Dependencies (`requirements.txt`)
- `fastapi>=0.110.0`
- `pydantic>=2.0.0`
- `uvicorn>=0.28.0`
- `streamlit>=1.30.0`
- `httpx>=0.27.0`
- `pytest>=8.0.0`
- `python-multipart>=0.0.9`
- `pandas`
- `numpy`
- `pillow`

---

## 4. Implemented FastAPI API Endpoints

| HTTP Method | Path | Summary / Responsibility | Validation Schema |
|---|---|---|---|
| `GET` | `/` | Root service banner & docs pointer | — |
| `GET` | `/health` | Health check endpoint | — |
| `GET` | `/api/dashboard/stats` | Aggregated metrics (docs, quizzes, scores) | `DashboardSummary` |
| `GET` | `/api/documents` | List uploaded PDF study documents | `List[DocumentResponse]` |
| `POST` | `/api/documents/upload` | Upload PDF file with type and size validation | `DocumentResponse` |
| `DELETE` | `/api/documents/{doc_id}` | Delete document record and purge physical file | `{message, id}` |
| `GET` | `/api/quizzes` | List all available practice quizzes | `List[QuizResponse]` |
| `GET` | `/api/quizzes/{quiz_id}` | Fetch quiz details along with MCQs and options | `QuizResponse` |
| `POST` | `/api/quizzes` | Create a new practice quiz and question set | `QuizCreate` → `QuizResponse` |
| `POST` | `/api/quizzes/{quiz_id}/submit` | Grade submitted answers and log score | `QuizSubmission` → `QuizAttemptResult` |
| `GET` | `/api/quizzes/attempts/history` | Retrieve historical student quiz attempts | `List[QuizAttemptResult]` |
| `GET` | `/api/tutor/messages/{session_id}`| Retrieve chat messages for a tutor session | `List[ChatMessageResponse]` |
| `POST` | `/api/tutor/messages` | Save user query or assistant tutor message | `ChatMessageCreate` → `ChatMessageResponse` |

---

## 5. Database Tables & Schema (SQLite: `backend/academic_assistant.db`)

1. **`documents`**:
   - `id` (INTEGER PRIMARY KEY)
   - `filename` (TEXT NOT NULL)
   - `file_size_kb` (REAL NOT NULL)
   - `file_path` (TEXT)
   - `upload_date` (TIMESTAMP DEFAULT CURRENT_TIMESTAMP)
   - `status` (TEXT DEFAULT 'uploaded')
   - `description` (TEXT)

2. **`quizzes`**:
   - `id` (INTEGER PRIMARY KEY)
   - `title` (TEXT NOT NULL)
   - `topic` (TEXT NOT NULL)
   - `difficulty` (TEXT DEFAULT 'Medium')
   - `total_questions` (INTEGER DEFAULT 0)
   - `created_at` (TIMESTAMP DEFAULT CURRENT_TIMESTAMP)

3. **`quiz_questions`**:
   - `id` (INTEGER PRIMARY KEY)
   - `quiz_id` (INTEGER NOT NULL, FK to `quizzes.id`)
   - `question_text` (TEXT NOT NULL)
   - `option_a`, `option_b`, `option_c`, `option_d` (TEXT NOT NULL)
   - `correct_option` (TEXT NOT NULL)
   - `explanation` (TEXT)

4. **`quiz_attempts`**:
   - `id` (INTEGER PRIMARY KEY)
   - `quiz_id` (INTEGER NOT NULL, FK to `quizzes.id`)
   - `student_id` (TEXT NOT NULL)
   - `score` (INTEGER NOT NULL)
   - `total_questions` (INTEGER NOT NULL)
   - `percentage` (REAL NOT NULL)
   - `attempted_at` (TIMESTAMP DEFAULT CURRENT_TIMESTAMP)

5. **`chat_messages`**:
   - `id` (INTEGER PRIMARY KEY)
   - `session_id` (TEXT NOT NULL)
   - `role` (TEXT NOT NULL: `user` or `assistant`)
   - `message` (TEXT NOT NULL)
   - `created_at` (TIMESTAMP DEFAULT CURRENT_TIMESTAMP)

---

## 6. Independent Test Results

### Backend Automated Test Suite (`tests/test_backend_unittest.py`)
Executed via:
```powershell
.\.venv\Scripts\python.exe -m unittest tests/test_backend_unittest.py -v
```
**Results:**
```text
test_01_root_and_health (tests.test_backend_unittest.TestBackendEndpoints) ... ok
test_02_dashboard_stats (tests.test_backend_unittest.TestBackendEndpoints) ... ok
test_03_list_and_upload_documents (tests.test_backend_unittest.TestBackendEndpoints) ... ok
test_04_quiz_flow (tests.test_backend_unittest.TestBackendEndpoints) ... ok
test_05_tutor_messages (tests.test_backend_unittest.TestBackendEndpoints) ... ok

----------------------------------------------------------------------
Ran 5 tests in 0.399s

OK (Status: PASS)
```

### Live Service Connectivity Verification
- `GET http://127.0.0.1:8000/openapi.json`: **HTTP 200 OK** (12 documented paths loaded)
- `GET http://localhost:8501`: **HTTP 200 OK** (Streamlit frontend active)

---

## 7. Current Unfinished Features / Pending Scope

1. **AI/ML & RAG Integration (Pavan & Balaji)**:
   - PDF text extraction, document chunking, TF-IDF vector retrieval, Gemini API LLM grounding, and autonomous Quiz generation from raw text are intentionally decoupled and not yet connected to the backend routes.
2. **Authentication / User Accounts**:
   - Endpoints currently use a default identifier (`student_1`) as JWT / session authentication was not implemented yet.
3. **External Cloud Storage**:
   - Documents are stored on local disk under `backend/uploads/` rather than an S3/GCS bucket.
