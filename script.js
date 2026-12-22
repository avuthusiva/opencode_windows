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
const instructions = document.getElementById("instructions");
const resultBox = document.getElementById("result");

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

  // Hide the question paper and show only the result
  instructions.hidden = true;
  form.hidden = true;

  resultBox.hidden = false;
  resultBox.innerHTML = "";

  const heading = document.createElement("h2");
  heading.textContent = "Your Result";

  const marksLine = document.createElement("p");
  marksLine.className = "result-marks";
  marksLine.textContent = `Marks Obtained: ${score} / ${TOTAL_QUESTIONS}`;

  const percentLine = document.createElement("p");
  percentLine.className = "result-percent";
  percentLine.textContent = `Percentage: ${percent}%`;

  resultBox.appendChild(heading);
  resultBox.appendChild(marksLine);
  resultBox.appendChild(percentLine);
  resultBox.scrollIntoView({ behavior: "smooth", block: "center" });
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  checkAnswers();
});
