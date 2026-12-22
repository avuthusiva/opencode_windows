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
const resetBtn = document.getElementById("reset-btn");

function clearFeedback() {
  document.querySelectorAll(".question").forEach((fieldset) => {
    fieldset.classList.remove("correct", "incorrect", "unanswered");
  });
  document.querySelectorAll(".option").forEach((label) => {
    label.classList.remove("answer-correct", "answer-wrong");
  });
  resultBox.hidden = true;
  resultBox.textContent = "";
  resultBox.classList.remove("pass", "needs-work");
}

function checkAnswers() {
  let score = 0;
  let unanswered = 0;

  document.querySelectorAll(".question").forEach((fieldset) => {
    const name = fieldset.dataset.question;
    const selected = form.querySelector(`input[name="${name}"]:checked`);
    const correct = ANSWER_KEY[name];

    fieldset.classList.remove("correct", "incorrect", "unanswered");
    fieldset.querySelectorAll(".option").forEach((label) => {
      label.classList.remove("answer-correct", "answer-wrong");
    });

    // Highlight the correct option so the student can learn from it
    const correctLabel = fieldset.querySelector(
      `.option[data-option="${correct}"]`
    );
    if (correctLabel) {
      correctLabel.classList.add("answer-correct");
    }

    if (!selected) {
      unanswered += 1;
      fieldset.classList.add("unanswered");
      return;
    }

    if (selected.value === correct) {
      score += 1;
      fieldset.classList.add("correct");
    } else {
      fieldset.classList.add("incorrect");
      const wrongLabel = selected.closest(".option");
      if (wrongLabel) {
        wrongLabel.classList.add("answer-wrong");
      }
    }
  });

  const percent = Math.round((score / TOTAL_QUESTIONS) * 100);
  resultBox.hidden = false;
  resultBox.classList.remove("pass", "needs-work");

  if (score >= 3) {
    resultBox.classList.add("pass");
  } else {
    resultBox.classList.add("needs-work");
  }

  resultBox.innerHTML = "";

  const scoreLine = document.createElement("div");
  scoreLine.textContent = `Score: ${score} / ${TOTAL_QUESTIONS} (${percent}%)`;

  const note = document.createElement("small");
  if (unanswered > 0) {
    note.textContent = `You left ${unanswered} question${unanswered > 1 ? "s" : ""} unanswered. Green shows the correct answer.`;
  } else if (score === TOTAL_QUESTIONS) {
    note.textContent = "Excellent! All answers are correct.";
  } else if (score >= 3) {
    note.textContent = "Good work! Review the red questions and try again.";
  } else {
    note.textContent = "Keep practising. Green highlights show the correct answers.";
  }

  resultBox.appendChild(scoreLine);
  resultBox.appendChild(note);
  resultBox.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  checkAnswers();
});

// If the student changes an answer after checking, clear old feedback
// so they can click "Check Answers" again for a fresh score.
form.addEventListener("change", () => {
  if (!resultBox.hidden) {
    clearFeedback();
  }
});

resetBtn.addEventListener("click", () => {
  form.reset();
  clearFeedback();
  const firstQuestion = document.querySelector(".question");
  if (firstQuestion) {
    firstQuestion.scrollIntoView({ behavior: "smooth", block: "center" });
  }
});
