# Exam Paper

A small practice project using the basics learned so far:
project folder, HTML/CSS/JS, terminal, and Git checkpoints.

## Goal

Build a simple "Exam Paper" web page where:

1. The page shows an exam title and instructions.
2. It displays 5 multiple-choice questions (one question at a time or all together).
3. The user picks one option per question.
4. Clicking **Check Answers** shows the score and marks right/wrong.
5. A **Reset** button clears the answers.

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

1. **HTML first** — title, instructions, 5 questions with 4 options each, Check and Reset buttons.
2. **CSS next** — clean layout, spacing, readable fonts, responsive on laptop/mobile.
3. **JS last** — store correct answers, calculate score on click, display result, reset.
4. **Git checkpoint** — after each working step, run `git status`, review diff, make a small commit.

## Acceptance Criteria

- Opens in browser with no errors (F12 console clean).
- 5 questions, each with 4 options; only one option selectable per question.
- Check Answers shows: "Score: X / 5" and highlights correct/incorrect.
- Check Answers works only after selecting at least one answer (or clearly shows 0).
- Reset clears all selections and result text.
- No external libraries needed (plain HTML, CSS, JS).

## How to run

Open `index.html` in a browser. No build step needed.

## Rules for this project

- Start with the smallest working version.
- Test after every small change.
- Ask for help when stuck > 20 minutes.
- Write what broke and how you fixed it in `docs/notes.md`.
