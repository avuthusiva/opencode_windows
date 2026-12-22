const form = document.getElementById("exam-form");
const instructions = document.getElementById("instructions");
const resultBox = document.getElementById("result");
const studentChip = document.getElementById("student-chip");
const timerBox = document.getElementById("timer-box");
const timerLabel = document.getElementById("timer-label");
const timerValue = document.getElementById("timer-value");
const submitBtn = document.getElementById("submit-btn");

const EXAM_DURATION_SECONDS = 1200; // 20 minutes
let timerId = null;
let isSubmitting = false;
let examCompleted = false;

const studentName = sessionStorage.getItem("student_name") || "Student";
const hallTicket = sessionStorage.getItem("hall_ticket") || "";

if (studentName && hallTicket) {
  studentChip.textContent = `Student: ${studentName} (${hallTicket})`;
  studentChip.hidden = false;
}

const GRADE_SCALE = [
  { grade: "A", range: "70% and above" },
  { grade: "B", range: "60% to 69%" },
  { grade: "C", range: "50% to 59%" },
  { grade: "D", range: "35% to 49%" },
  { grade: "Fail", range: "Below 35%" }
];

function getGreeting(percent) {
  if (percent >= 70) return "Excellent! You did a great job.";
  if (percent >= 60) return "Very good! Keep up the good work.";
  if (percent >= 50) return "Good job! A little more practice will make it even better.";
  if (percent >= 35) return "Nice try! Keep practising to improve.";
  return "Don't give up! Review the questions and try again.";
}

// Fetch allocated 25 questions from backend API
async function loadExamQuestions() {
  if (!hallTicket) {
    alert("Hall ticket not found. Please log in first.");
    window.location.href = "login.html";
    return;
  }

  try {
    const res = await fetch(`/api/exam-questions/${encodeURIComponent(hallTicket)}`);
    if (!res.ok) {
      window.location.href = "login.html?session=expired";
      return;
    }

    const data = await res.json();
    renderQuestions(data.questions);
    startTimer();
  } catch (err) {
    console.error("Error loading questions:", err);
    alert("Backend server not responding.");
  }
}

function renderQuestions(questionsList) {
  const submitDiv = form.querySelector(".actions");

  questionsList.forEach((qObj) => {
    const qNum = `q${qObj.order}`;
    const fieldset = document.createElement("fieldset");
    fieldset.className = "question";
    fieldset.dataset.question = qNum;

    const legend = document.createElement("legend");
    legend.innerHTML = `<span class="qnum">Q${qObj.order}</span> ${qObj.question}`;
    fieldset.appendChild(legend);

    if (qObj.topic) {
      const topicTag = document.createElement("p");
      topicTag.className = "topic-tag";
      const complexityLabel = qObj.complexity ? `<span class="complexity complexity-${qObj.complexity.toLowerCase()}">${qObj.complexity}</span> · ` : "";
      topicTag.innerHTML = `${complexityLabel}Topic: ${qObj.topic}`;
      fieldset.appendChild(topicTag);
    }

    const optionsDiv = document.createElement("div");
    optionsDiv.className = "options";

    qObj.options.forEach((optText, optIdx) => {
      const optLetter = String.fromCharCode(65 + optIdx); // A, B, C, D
      const label = document.createElement("label");
      label.className = "option";

      const input = document.createElement("input");
      input.type = "radio";
      input.name = qNum;
      input.value = optText;

      const span = document.createElement("span");
      span.textContent = `${optLetter}. ${optText}`;

      label.appendChild(input);
      label.appendChild(span);
      optionsDiv.appendChild(label);
    });

    fieldset.appendChild(optionsDiv);
    form.insertBefore(fieldset, submitDiv);
  });
}

loadExamQuestions();

// ---------- 2-minute countdown timer ----------
function formatTime(totalSeconds) {
  const mins = String(Math.floor(totalSeconds / 60)).padStart(2, "0");
  const secs = String(totalSeconds % 60).padStart(2, "0");
  return `${mins}:${secs}`;
}

function stopTimer() {
  if (timerId !== null) {
    window.clearInterval(timerId);
    timerId = null;
  }
}

function startTimer() {
  let remaining = EXAM_DURATION_SECONDS;

  timerBox.hidden = false;
  timerBox.classList.remove("warning", "expired");
  timerLabel.textContent = "Time Left";
  timerValue.textContent = formatTime(remaining);
  stopTimer();

  timerId = window.setInterval(() => {
    remaining -= 1;
    timerValue.textContent = formatTime(Math.max(0, remaining));

    if (remaining <= 30 && remaining > 0) {
      timerBox.classList.add("warning");
    }

    if (remaining <= 0) {
      stopTimer();
      timerBox.classList.remove("warning");
      timerBox.classList.add("expired");
      timerLabel.textContent = "Time Up";
      submitExam(true); // auto-submit
    }
  }, 1000);
}

// ---------- Submit (manual or automatic) ----------
function lockExam() {
  submitBtn.disabled = true;
  form.querySelectorAll("input").forEach((input) => {
    input.disabled = true;
  });
}

function unlockExam() {
  submitBtn.disabled = false;
  form.querySelectorAll("input").forEach((input) => {
    input.disabled = false;
  });
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  submitExam(false);
});

async function submitExam(isAuto) {
  if (isSubmitting || examCompleted) return;
  isSubmitting = true;
  stopTimer();
  lockExam();

  // Collect user selected answers (disabled inputs keep their checked value)
  const userAnswers = {};
  form.querySelectorAll(".question").forEach((fieldset) => {
    const checked = fieldset.querySelector("input:checked");
    if (checked) {
      userAnswers[fieldset.dataset.question] = checked.value;
    }
  });

  try {
    const res = await fetch("/api/submit-exam", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        hall_ticket: hallTicket,
        answers: userAnswers
      })
    });

    if (!res.ok) {
      throw new Error("Submission failed");
    }

    const data = await res.json();
    examCompleted = true;
    timerBox.hidden = true;
    showResult(data.score, data.percent, data.grade, isAuto);
  } catch (err) {
    console.error("Submission error:", err);
    alert(
      isAuto
        ? "Time is up, but auto-submit failed. Please click Submit."
        : "Could not reach backend to submit answers."
    );
    unlockExam();
    isSubmitting = false;
  }
}

function showResult(score, percent, grade, isAuto = false) {
  instructions.hidden = true;
  form.hidden = true;

  resultBox.hidden = false;
  resultBox.innerHTML = "";

  const heading = document.createElement("h2");
  heading.textContent = "Your Result";

  const studentLine = document.createElement("p");
  studentLine.className = "result-student";
  studentLine.textContent = `Student: ${studentName} (${hallTicket})`;

  const greetingLine = document.createElement("p");
  greetingLine.className = "result-greeting";
  greetingLine.textContent = isAuto
    ? "Time is up! Your answers were submitted automatically."
    : getGreeting(percent);

  const marksLine = document.createElement("p");
  marksLine.className = "result-marks";
  marksLine.textContent = `Marks Obtained: ${score} / 25 (Net)`;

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
