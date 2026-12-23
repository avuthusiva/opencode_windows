# opencode_windows

This repository contains several projects:

- `exam_paper` — an Exam Paper web application with a FastAPI/DuckDB backend.
- `age-battery-charging` — an Expo application for battery charging details.
- `sudoku` — a Sudoku project and web interface.

## Exam Paper

A small practice project using HTML/CSS/JavaScript and a FastAPI/DuckDB backend.

### Exam content (Class 10 Mathematics)

The application contains 10,000 questions across 25 distinct topics, 400 per topic.
At login, 25 distinct topics are chosen and one random question per topic is allocated.
Answers are stored in `student_answers` with timestamps; final results are stored in `submissions`.

### Scoring

- Each correct answer: +1 mark.
- Each wrong answer: −0.33 marks.
- Unanswered questions: 0 marks.
- Percentage = (net marks / 25) × 100.
- Grade: >=70 A, 60–69 B, 50–59 C, 35–49 D, below 35 Fail.

### Timer

- 20 minutes (1200 seconds) once questions load.
- The countdown turns red in the last 30 seconds.
- At `00:00`, the exam locks and auto-submits the answers filled so far.

### Run

From the `exam_paper` project directory:

1. Start the backend with `python backend/app.py` (or your project's configured FastAPI command).
2. Open `http://127.0.0.1:8000/login.html`.
