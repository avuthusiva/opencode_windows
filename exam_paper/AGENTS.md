# Class 10 Mathematics Practice Test — Agent Guide

## Project Overview

A full-stack **Class 10 Mathematics practice exam** application with:

- **Frontend**: Vanilla HTML/CSS/JS (no frameworks)
- **Backend**: FastAPI + DuckDB (embedded analytical database)
- **Question Bank**: 10,000 questions across 25 topics × 3 complexity levels
- **Exam Flow**: Signup → Login → 25 questions (9 Simple, 8 Medium, 8 Hard) → 20-min timer → Auto-submit → Results

---

## Quick Start

```bash
cd /home/siva/Desktop/work/opencode/exam_paper

# 1. Start the backend (serves API + frontend on same port)
.venv/bin/python backend/app.py

# 2. Open in browser
# http://127.0.0.1:8000/login.html
```

**Requirements**: Python 3.10+, `fastapi`, `uvicorn`, `duckdb`, `pydantic`, `passlib[bcrypt]`, `email-validator` (all in `.venv`)

---

## Architecture

```
exam_paper/
├── backend/
│   ├── app.py              # FastAPI server + DuckDB logic
│   └── exam_data.duckdb    # Embedded database (auto-created)
├── index.html              # Exam page (questions + timer + result)
├── login.html              # Signup / Login page
├── script.js               # Exam logic (render, timer, submit)
├── login.js                # Auth logic (tabs, validation, API calls)
├── styles.css              # All styling
├── questions.js            # (legacy — no longer used; questions come from DB)
└── README.md               # Project documentation
```

### Data Flow

1. **Signup** → `POST /api/signup` → hash password (bcrypt) → store in `students`
2. **Login** → `POST /api/login` → verify hash → pick 25 distinct topics + complexity mix → store in `student_allocated_questions`
3. **Load Exam** → `GET /api/exam-questions/{hall_ticket}` → returns 25 questions with options (correct answer **not** sent)
4. **Submit** → `POST /api/submit-exam` → grade server-side → store answers in `student_answers` + summary in `submissions`
5. **Timer** → 20 min countdown in browser; auto-submits on expiry

---

## Database Schema (DuckDB)

| Table | Purpose |
|---|---|
| `students` | `hall_ticket` (PK), `name`, `email`, `password_hash` |
| `questions_bank` | 10,000 questions: `id`, `topic`, `complexity`, `question`, `option_a/b/c/d`, `correct_answer` |
| `student_allocated_questions` | Per-exam allocation: `hall_ticket`, `question_id`, `question_order`, `topic`, `complexity` |
| `student_answers` | Per-question responses: `hall_ticket`, `question_id`, `selected_answer`, `is_correct`, `submitted_at` |
| `submissions` | Final result: `hall_ticket`, `score`, `percent`, `grade`, `submitted_at` |

### Question Bank Composition

- **25 topics** (Class 10 Maths syllabus): HCF/LCM, Prime Factorisation, Irrational Numbers, Polynomials, Linear/Quadratic Equations, AP, Triangles, Coordinate Geometry, Trigonometry, Heights/Distances, Circles, Areas/Volumes, Statistics, Probability
- **3 complexities**: Simple (9), Medium (8), Hard (8) per exam
- **400 questions per topic** (~133 per complexity) = **10,000 total**
- **4 unique options** per question (validated at seed time)

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `POST` | `/api/signup` | Create account: `{name, hall_ticket, email, password}` |
| `POST` | `/api/login` | Authenticate: `{hall_ticket, password}` → allocates questions |
| `GET` | `/api/exam-questions/{hall_ticket}` | Returns 25 questions (no correct answers) |
| `POST` | `/api/submit-exam` | Submit: `{hall_ticket, answers: {q1: "...", ...}}` |
| `GET` | `/api/all-results` | Admin: all submissions joined with student names |

### Example: Signup
```bash
curl -X POST http://127.0.0.1:8000/api/signup \
  -H "Content-Type: application/json" \
  -d '{"name":"John Doe","hall_ticket":"HT2026001","email":"john@school.edu","password":"secret123"}'
```

### Example: Login
```bash
curl -X POST http://127.0.0.1:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{"hall_ticket":"HT2026001","password":"secret123"}'
```

---

## Frontend Details

### Timer (`script.js`)
- `EXAM_DURATION_SECONDS = 1200` (20 minutes)
- Starts **after questions load** (not during login)
- Top-right fixed card: `20:00` → `00:00`
- Last 30s: red warning (`warning` class)
- At `00:00`: locks inputs, auto-submits, shows "Time is up!" message

### Grading
- Correct: +1 mark
- Wrong: −0.33 marks
- Unanswered: 0 marks
- Net score = max(0, correct − 0.33 × wrong)
- Percentage = (net / 25) × 100
- Grade: A ≥70, B 60–69, C 50–59, D 35–49, Fail <35

### Result Screen
- Student name + hall ticket
- Greeting (context-aware: auto-submit vs manual)
- Marks, Percentage, Grade
- Grade scale table with student's grade highlighted

---

## Development Commands

```bash
# Run backend with auto-reload (dev)
.venv/bin/python -m uvicorn backend.app:app --reload --port 8000

# Check syntax
node --check script.js
node --check login.js
.venv/bin/python -m py_compile backend/app.py

# Inspect database
.venv/bin/python -c "
import duckdb
con = duckdb.connect('backend/exam_data.duckdb')
print(con.execute('SELECT topic, complexity, COUNT(*) FROM questions_bank GROUP BY topic, complexity').fetchall())
con.close()
"

# Clean test data
.venv/bin/python -c "
import duckdb
con = duckdb.connect('backend/exam_data.duckdb')
for t in ['student_answers','student_allocated_questions','submissions','students']:
    con.execute(f\"DELETE FROM {t} WHERE hall_ticket LIKE 'HTTEST%'\")
con.close()
"
```

---

## Common Issues & Fixes

| Issue | Cause | Fix |
|---|---|---|
| `400: Table "students" does not have column "password_hash"` | Old schema | Drop/recreate `students` table (see init_db in `app.py`) |
| `404: No questions allocated` | Stale `sessionStorage` hall ticket | Clear `sessionStorage` or logout/login |
| `401: Invalid hall ticket or password` | Wrong credentials | Check case, ensure signup completed |
| Timer not starting | Questions failed to load | Check console for `/api/exam-questions` errors |
| `duckdb.IOException: Conflicting lock` | External script holds DB open | Close external connections; server retries 15×0.2s |

---

## Security Notes

- Passwords hashed with **bcrypt** (cost 12) — never stored in plaintext
- Correct answers **never sent to frontend** — grading is server-side
- Hall ticket + password required for every exam action
- No JWT/session cookies — stateless API with `hall_ticket` as identifier
- For production: add HTTPS, rate limiting, CSRF tokens, secure cookies

---

## Extending the Project

| Feature | Where to Add |
|---|---|
| New topic | Add to `TOPICS` list + generator in `GENERATORS` (backend/app.py) |
| Change exam size | Modify `TOTAL_QUESTIONS`, `COMPLEXITY_MIX` |
| Change timer | Modify `EXAM_DURATION_SECONDS` in `script.js` |
| Add question review | Extend `/api/submit-exam` response + result screen |
| Leaderboard | Query `submissions` joined with `students` |
| Export results | Add `GET /api/export/{hall_ticket}` → CSV/JSON |

---

## File-by-File Responsibilities

| File | Responsibility |
|---|---|
| `backend/app.py` | API routes, DB init/seed, auth, grading, static file serving |
| `index.html` | Exam page structure (header, instructions, form, result section) |
| `script.js` | Question rendering, 20-min timer, answer collection, submit, result display |
| `login.html` | Auth page with tabbed Signup/Login forms, exam details, grade table |
| `login.js` | Tab switching, client validation, API calls, sessionStorage handling |
| `styles.css` | All styling: layout, timer card, question cards, auth tabs, result screen |
| `questions.js` | Legacy — kept for reference; questions now served from DB |

---

## License / Ownership

Internal practice project — no external dependencies beyond Python stdlib + listed packages. All code is original.