const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

// Tab switching
const tabLogin = document.getElementById("tab-login");
const tabSignup = document.getElementById("tab-signup");
const panelLogin = document.getElementById("panel-login");
const panelSignup = document.getElementById("panel-signup");

function showTab(which) {
  if (which === "login") {
    tabLogin.classList.add("active");
    tabLogin.setAttribute("aria-selected", "true");
    tabSignup.classList.remove("active");
    tabSignup.setAttribute("aria-selected", "false");
    panelLogin.hidden = false;
    panelLogin.classList.add("active");
    panelSignup.hidden = true;
    panelSignup.classList.remove("active");
  } else {
    tabSignup.classList.add("active");
    tabSignup.setAttribute("aria-selected", "true");
    tabLogin.classList.remove("active");
    tabLogin.setAttribute("aria-selected", "false");
    panelSignup.hidden = false;
    panelSignup.classList.add("active");
    panelLogin.hidden = true;
    panelLogin.classList.remove("active");
  }
}

tabLogin.addEventListener("click", () => showTab("login"));
tabSignup.addEventListener("click", () => showTab("signup"));

// Show signup tab if redirected with ?signup=true
if (new URLSearchParams(window.location.search).get("signup") === "true") {
  showTab("signup");
}

// --- SIGNUP FORM ---
const signupForm = document.getElementById("signup-form");
const signupError = document.getElementById("signup-error");

function showSignupError(msg) {
  signupError.textContent = msg;
  signupError.hidden = false;
}

signupForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  signupError.hidden = true;

  const name = document.getElementById("signup-name").value.trim();
  const hall_ticket = document.getElementById("signup-hall-ticket").value.trim();
  const email = document.getElementById("signup-email").value.trim();
  const password = document.getElementById("signup-password").value;
  const confirmPassword = document.getElementById("signup-confirm-password").value;

  if (!name) return showSignupError("Please enter your full name.");
  if (hall_ticket.length < 5) return showSignupError("Hall ticket must be at least 5 characters.");
  if (!EMAIL_REGEX.test(email)) return showSignupError("Please enter a valid email address.");
  if (password.length < 6) return showSignupError("Password must be at least 6 characters.");
  if (password !== confirmPassword) return showSignupError("Passwords do not match.");

  try {
    const response = await fetch("/api/signup", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, hall_ticket, email, password })
    });

    const data = await response.json();

    if (response.ok) {
      // Switch to login tab with success message
      showTab("login");
      document.getElementById("login-error").textContent = "Account created! Please log in.";
      document.getElementById("login-error").classList.remove("login-error");
      document.getElementById("login-error").classList.add("login-success");
      document.getElementById("login-error").hidden = false;
      signupForm.reset();
    } else {
      showSignupError(data.detail || "Signup failed. Please try again.");
    }
  } catch (e) {
    console.error("Signup error:", e);
    showSignupError("Backend server not running. Start it and try again.");
  }
});

// --- LOGIN FORM ---
const loginForm = document.getElementById("login-form");
const loginHallTicket = document.getElementById("login-hall-ticket");
const loginPassword = document.getElementById("login-password");
const loginError = document.getElementById("login-error");

function showLoginError(msg) {
  loginError.textContent = msg;
  loginError.className = "login-error";
  loginError.hidden = false;
}

function showLoginSuccess(msg) {
  loginError.textContent = msg;
  loginError.className = "login-success";
  loginError.hidden = false;
}

loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  loginError.hidden = true;

  const hall_ticket = loginHallTicket.value.trim();
  const password = loginPassword.value;

  if (!hall_ticket) return showLoginError("Please enter your hall ticket number.");
  if (!password) return showLoginError("Please enter your password.");

  try {
    const response = await fetch("/api/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ hall_ticket, password })
    });

    const data = await response.json();

    if (response.ok) {
      sessionStorage.setItem("student_name", data.message.replace("Welcome, ", "").replace("! 25 questions...", ""));
      sessionStorage.setItem("hall_ticket", hall_ticket);
      window.location.href = "index.html";
    } else {
      showLoginError(data.detail || "Login failed. Please check your credentials.");
    }
  } catch (e) {
    console.error("Login error:", e);
    showLoginError("Backend server not running. Start it and try again.");
  }
});

// Clear error on input
["signup-name", "signup-hall-ticket", "signup-email", "signup-password", "signup-confirm-password"].forEach(id => {
  document.getElementById(id)?.addEventListener("input", () => signupError.hidden = true);
});
["login-hall-ticket", "login-password"].forEach(id => {
  document.getElementById(id)?.addEventListener("input", () => loginError.hidden = true);
});