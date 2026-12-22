const loginForm = document.getElementById("login-form");
const nameInput = document.getElementById("student-name");
const htInput = document.getElementById("hall-ticket");
const emailInput = document.getElementById("email-id");
const loginError = document.getElementById("login-error");

const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function showError(msg) {
  loginError.textContent = msg;
  loginError.hidden = false;
}

function formatApiError(detail) {
  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg || String(item)).join("; ");
  }
  return detail || "Login failed. Check backend.";
}

// Friendly message when redirected from an expired exam session
if (new URLSearchParams(window.location.search).get("session") === "expired") {
  showError("Your previous test session has expired. Please log in again.");
}

loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  loginError.hidden = true;

  const name = nameInput.value.trim();
  const hall_ticket = htInput.value.trim();
  const email = emailInput.value.trim();

  // Basic Validation
  if (!name) return showError("Please enter your full name.");
  if (hall_ticket.length < 5) return showError("Hall ticket must be at least 5 characters.");
  if (!EMAIL_REGEX.test(email)) return showError("Please enter a valid email address.");

  try {
    const response = await fetch("/api/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, hall_ticket, email })
    });

    if (response.ok) {
      sessionStorage.setItem("student_name", name);
      sessionStorage.setItem("hall_ticket", hall_ticket);
      window.location.href = "index.html";
    } else {
      const err = await response.json().catch(() => ({}));
      showError(formatApiError(err.detail));
    }
  } catch (e) {
    console.error("Backend not reached:", e);
    showError("Backend server is not running. Start it and try again.");
  }
});
