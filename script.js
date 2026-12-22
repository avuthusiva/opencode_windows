// Correct answers for the 5 Class 10 Maths questions
const ANSWER_KEY = {
  q1: "A", // LCM = (a × b) / HCF = 1800 / 12 = 150
  q2: "A", // x² − 5x + 6 = (x − 2)(x − 3) => x = 2, 3
  q3: "A", // distance = √((4−2)² + (1−3)²) = √8
  q4: "B", // sin 30° + cos 60° = 1/2 + 1/2 = 1
  q5: "B"  // P(not E) = 1 − 0.65 = 0.35
};

const TOTAL_QUESTIONS = 5;

const form = document.getElementById("exam-form");
const resultBox = document.getElementById("result");

function clearFeedback() {
  resultBox.hidden = true;
  resultBox.textContent = "";
}

function checkAnswers() {
  let score = 0;

  document.querySelectorAll(".question").forEach((fieldset) => {
    const name = fieldset.dataset.question;
    const selected = form.querySelector(`input[name="${name}"]:checked`);
    if (selected && selected.value === ANSWER_KEY[name]) {
      score += 1;
    }
  });

  const percent = Math.round((score / TOTAL_QUESTIONS) * 100);

  resultBox.hidden = false;
  resultBox.innerHTML = "";

  const scoreLine = document.createElement("div");
  scoreLine.textContent = `Correct answers: ${score} / ${TOTAL_QUESTIONS}`;

  const percentLine = document.createElement("small");
  percentLine.textContent = `Percentage: ${percent}%`;

  resultBox.appendChild(scoreLine);
  resultBox.appendChild(percentLine);
  resultBox.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  checkAnswers();
});

// If the student changes an answer after submitting, hide the old result
// so they can submit again for a fresh score.
form.addEventListener("change", () => {
  if (!resultBox.hidden) {
    clearFeedback();
  }
});
