# Exam Paper

A small practice project using the basics learned so far:
project folder, HTML/CSS/JS, terminal, and Git checkpoints.

## Goal

Build a simple "Exam Paper" web page where:

1. The page shows an exam title and instructions.
2. It displays 5 multiple-choice questions (one question at a time or all together).
3. The user picks one option per question.
4. Clicking **Submit** shows only how many questions were answered correctly and the percentage.
5. Changing an answer clears old result so the user can submit again.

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
| index.html | Page structure and content |
| styles.css | Styling and layout |
| script.js | Interactivity: checking answers and score |
| README.md | Project explanation (this file) |
| docs/notes.md | Your notes: what you tried, errors, fixes |
| assets/ | Any images/icons |

## Build order (one small step at a time)

1. **HTML first** — title, instructions, 5 questions with 4 options each, and a Submit button.
2. **CSS next** — clean layout, spacing, readable fonts, responsive on laptop/mobile.
3. **JS last** — store correct answers, calculate score on click, display result.
4. **Git checkpoint** — after each working step, run `git status`, review diff, make a small commit.

## Acceptance Criteria

- Opens in browser with no errors (F12 console clean).
- 5 questions, each with 4 options; only one option selectable per question.
- Submit shows: "Correct answers: X / 5" and "Percentage: Y%".
- No per-question right/wrong highlighting is shown.
- Submit clearly shows 0 / 5 if no answers are selected.
- Changing an answer clears old result so the user can submit again.
- No external libraries needed (plain HTML, CSS, JS).

## How to run

Open `index.html` in a browser. No build step needed.

## Rules for this project

- Start with the smallest working version.
- Test after every small change.
- Ask for help when stuck > 20 minutes.
- Write what broke and how you fixed it in `docs/notes.md`.
