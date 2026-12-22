const loginForm = document.getElementById("login-form");
const nameInput = document.getElementById("student-name");
const nameError = document.getElementById("name-error");

loginForm.addEventListener("submit", (event) => {
  event.preventDefault();

  const studentName = nameInput.value.trim();

  if (!studentName) {
    nameError.hidden = false;
    nameInput.focus();
    return;
  }

  nameError.hidden = true;
  window.location.href = `index.html?name=${encodeURIComponent(studentName)}`;
});

nameInput.addEventListener("input", () => {
  if (!nameError.hidden) {
    nameError.hidden = true;
  }
});
