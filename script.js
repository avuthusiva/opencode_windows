// Correct answers for the 5 Class 10 Maths questions
const ANSWER_KEY = {
  q1: "A", // LCM = (a × b) / HCF = 1800 / 12 = 150
  q2: "A", // x² − 5x + 6 = (x − 2)(x − 3) => x = 2, 3
  q3: "A", // distance = √((4−2)² + (1−3)²) = √8
  q4: "B", // sin 30° + cos 60° = 1/2 + 1/2 = 1
  q5: "B"  // P(not E) = 1 − 0.65 = 0.35
};

const TOTAL_QUESTIONS = 5;
const WRONG_PENALTY = 0.33;

const form = document.getElementById("exam-form");
const instructions = document.getElementById("instructions");
const resultBox = document.getElementById("result");
const studentChip = document.getElementById("student-chip");

const studentName =
  new URLSearchParams(window.location.search).get("name")?.trim() || "";

if (studentName) {
  studentChip.textContent = `Student: ${studentName}`;
  studentChip.hidden = false;
}

const GRADE_SCALE = [
  { grade: "A", range: "70% and above" },
  { grade: "B", range: "60% to 69%" },
  { grade: "C", range: "50% to 59%" },
  { grade: "D", range: "35% to 49%" },
  { grade: "Fail", range: "Below 35%" }
];

function getGrade(percent) {
  if (percent >= 70) return "A";
  if (percent >= 60) return "B";
  if (percent >= 50) return "C";
  if (percent >= 35) return "D";
  return "Fail";
}

function getGreeting(percent) {
  if (percent >= 70) return "Excellent! You did a great job.";
  if (percent >= 60) return "Very good! Keep up the good work.";
  if (percent >= 50) return "Good job! A little more practice will make it even better.";
  if (percent >= 35) return "Nice try! Keep practising to improve.";
  return "Don't give up! Review the questions and try again.";
}

function checkAnswers() {
  let correct = 0;
  let wrong = 0;

  document.querySelectorAll(".question").forEach((fieldset) => {
    const name = fieldset.dataset.question;
    const selected = form.querySelector(`input[name="${name}"]:checked`);

    if (!selected) {
      return;
    }

    if (selected.value === ANSWER_KEY[name]) {
      correct += 1;
    } else {
      wrong += 1;
    }
  });

  const score = Number((correct - wrong * WRONG_PENALTY).toFixed(2));
  const percent = Math.round((score / TOTAL_QUESTIONS) * 10000) / 100;
  const grade = getGrade(percent);

  // Hide the question paper and show only the result
  instructions.hidden = true;
  form.hidden = true;

  resultBox.hidden = false;
  resultBox.innerHTML = "";

  const heading = document.createElement("h2");
  heading.textContent = "Your Result";

  const studentLine = document.createElement("p");
  studentLine.className = "result-student";
  studentLine.textContent = studentName ? `Student: ${studentName}` : "Student";
  studentLine.hidden = !studentName;

  const greetingLine = document.createElement("p");
  greetingLine.className = "result-greeting";
  greetingLine.textContent = getGreeting(percent);

  const marksLine = document.createElement("p");
  marksLine.className = "result-marks";
  marksLine.textContent = `Marks Obtained: ${score} / ${TOTAL_QUESTIONS}`;

  const percentLine = document.createElement("p");
  percentLine.className = "result-percent";
  percentLine.textContent = `Percentage: ${percent}%`;

  const gradeLine = document.createElement("p");
  gradeLine.className = "result-grade";
  gradeLine.textContent = `Grade: ${grade}`;

  const scale = document.createElement("table");
  scale.className = "grade-scale";

  const caption = document.createElement("caption");
  caption.textContent = "Grade Scale";
  scale.appendChild(caption);

  const thead = document.createElement("thead");
  const headRow = document.createElement("tr");
  ["Grade", "Percentage"].forEach((text) => {
    const th = document.createElement("th");
    th.scope = "col";
    th.textContent = text;
    headRow.appendChild(th);
  });
  thead.appendChild(headRow);
  scale.appendChild(thead);

  const tbody = document.createElement("tbody");
  GRADE_SCALE.forEach((item) => {
    const tr = document.createElement("tr");
    if (item.grade === grade) {
      tr.className = "current-grade";
    }

    const gradeCell = document.createElement("td");
    gradeCell.textContent = item.grade;

    const rangeCell = document.createElement("td");
    rangeCell.textContent = item.range;

    tr.appendChild(gradeCell);
    tr.appendChild(rangeCell);
    tbody.appendChild(tr);
  });
  scale.appendChild(tbody);

  resultBox.appendChild(heading);
  resultBox.appendChild(studentLine);
  resultBox.appendChild(greetingLine);
  resultBox.appendChild(marksLine);
  resultBox.appendChild(percentLine);
  resultBox.appendChild(gradeLine);
  resultBox.appendChild(scale);
  resultBox.scrollIntoView({ behavior: "smooth", block: "center" });
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  checkAnswers();
});
