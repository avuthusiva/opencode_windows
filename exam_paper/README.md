# Exam Paper

A small practice project using the basics learned so far:
project folder, HTML/CSS/JS, terminal, and Git checkpoints.

## Goal

Build a simple "Exam Paper" web page where:

1. The page shows an exam title and instructions.
2. It displays 5 multiple-choice questions (one question at a time or all together).
3. The user picks one option per question.
4. Clicking **Submit** hides the question paper and shows only marks obtained and percentage.
5. Refresh the page to start the test again.

## Exam content (Class 10 Mathematics — 5 MCQs)

Keep these answers in mind for the JavaScript step later; do not display them
on the page itself.

| Q# | Question | Options | Correct |
|---|---|---|---|
| 1 | If HCF(a, b) = 12 and a × b = 1800, then LCM(a, b) = ? | A) 150  B) 300  C) 3600  D) 120 | A |
| 2 | The roots of x² − 5x + 6 = 0 are: | A) 2, 3  B) −2, −3  C) 1, 6  D) −1, −6 | A |
| 3 | The distance between points (2, 3) and (4, 1) is: | A) √8  B) 8  C) √2  D) 4 | A |
| 4 | sin 30° + cos 60° = ? | A) 1/2  B) 1  C) √3/2  D) 0 | B |
| 5 | The probability of an event E is 0.65. Then P(not E) is: | A) 0.65  B) 0.35  C) 1.65  D) 0.5 | B |

## Files

| File | Purpose |
|---|---|
| login.html | Student login page with exam and grade details |
| login.js | Validates name and opens the exam page |
| index.html | Page structure and content |
| styles.css | Styling and layout |
| script.js | Interactivity: checking answers and score |
| README.md | Project explanation (this file) |
| docs/notes.md | Your notes: what you tried, errors, fixes |
| assets/ | Any images/icons |

## Current app (frontend + backend)

- `backend/app.py`: FastAPI server + DuckDB database (`backend/exam_data.duckdb`).
- 10,000 questions across 25 distinct Class 10 Maths topics, 400 per topic.
- Each question has 4 unique options and exactly 1 correct answer.
- At login, 25 distinct topics are chosen and 1 random question per topic is allocated.
- Answers are stored in `student_answers` with a timestamp; final results in `submissions`.

## Scoring

- Each correct answer: +1 mark.
- Each wrong answer: −0.33 marks.
- Unanswered questions: 0 marks.
- Percentage = (net marks / 25) × 100.
- Grade: >= 70 A, 60–69 B, 50–59 C, 35–49 D, below 35 Fail.

## Timer

- 20 minutes (1200 seconds) once questions load.
- Countdown shown in the top-right corner (`Time Left`), turns red in the last 30 seconds.
- When time reaches `00:00`, the exam locks and auto-submits the answers filled so far.

## Login flow

1. Open `http://127.0.0.1:8000/login.html`.
2. Enter name, hall ticket (5+ chars), valid email; see exam details and grade scale.
3. **Start Test** allocates 25 questions from 25 topics and opens `index.html`.
4. Submit manually or let the 2-minute timer auto-submit; result shows marks, percentage, grade, greeting, and grade scale.
4. **Git checkpoint** — after each working step, run `git status`, review diff, make a small commit.

## Acceptance Criteria

- Opens in browser with no errors (F12 console clean).
- 5 questions, each with 4 options; only one option selectable per question.
- Submit hides instructions and questions, then shows: "Marks Obtained: X / 5" (correct − 0.33 × wrong), "Percentage: Y%", and the grade.
- Negative marking (0.33 per wrong answer) is shown on the login/home page and in the exam instructions.
- Grade rule: >= 70% = A, 60–69% = B, 50–59% = C, 35–49% = D, below 35% = Fail.
- The result also shows the full grade scale, with the student's grade highlighted.
- A friendly greeting is shown based on the percentage (>=70 excellent, 60–69 very good, 50–59 good, 35–49 keep practising, below 35 don't give up).
- No per-question right/wrong highlighting is shown.
- Submit clearly shows 0 / 5 if no answers are selected.
- Refreshing the page restarts the test.
- No external libraries needed (plain HTML, CSS, JS).

## How to run

Open `index.html` in a browser. No build step needed.

## Rules for this project

- Start with the smallest working version.
- Test after every small change.
- Ask for help when stuck > 20 minutes.
- Write what broke and how you fixed it in `docs/notes.md`.
