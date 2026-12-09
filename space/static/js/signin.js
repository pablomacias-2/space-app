// SPACE sign-in: Firebase Auth checks the email and password in the browser,
// then Flask's /session route verifies the ID token and signs the user in.
import { initializeApp } from "https://www.gstatic.com/firebasejs/12.18.0/firebase-app.js";
import {
  connectAuthEmulator,
  createUserWithEmailAndPassword,
  getAuth,
  inMemoryPersistence,
  sendPasswordResetEmail,
  setPersistence,
  signInWithEmailAndPassword,
  signOut,
} from "https://www.gstatic.com/firebasejs/12.18.0/firebase-auth.js";

// ---------- Firebase setup (values come from Flask, see signin.html) ----------
const config = JSON.parse(document.getElementById("firebase-config").textContent);
const emulatorHost = JSON.parse(document.getElementById("auth-emulator").textContent);

const auth = getAuth(initializeApp(config));
if (emulatorHost) {
  // Local development: use the Auth emulator, never real accounts
  connectAuthEmulator(auth, `http://${emulatorHost}`, { disableWarnings: true });
}
// Flask's session cookie is what keeps users signed in, so Firebase doesn't store anything
await setPersistence(auth, inMemoryPersistence);

// ---------- Page elements ----------
const form = document.getElementById("signin-form");
const email = document.getElementById("email");
const password = document.getElementById("password");
const remember = document.getElementById("remember");
const submit = document.getElementById("submit-button");
const message = document.getElementById("form-error");
const title = document.getElementById("form-title");
const subtitle = document.getElementById("form-subtitle");
const switchPrompt = document.getElementById("switch-prompt");
const switchLink = document.getElementById("switch-mode");
const forgot = document.getElementById("forgot-password");
const toggle = document.getElementById("password-toggle");

let mode = "signin"; // or "signup"

const TEXT = {
  signin: {
    title: "Welcome back.",
    subtitle: "A fresh start, right where you left off.",
    button: "Sign in",
    busy: "Signing in…",
    prompt: "New to SPACE?",
    link: "Create an account",
    autocomplete: "current-password",
  },
  signup: {
    title: "Create your account.",
    subtitle: "Your notes, plans, and ideas, all in one place.",
    button: "Create account",
    busy: "Creating account…",
    prompt: "Already have an account?",
    link: "Sign in",
    autocomplete: "new-password",
  },
};

// Friendly messages for Firebase's error codes
const ERRORS = {
  "auth/invalid-credential": "That email and password don't match. Try again.",
  "auth/invalid-email": "Enter a valid email address.",
  "auth/email-already-in-use": "That email already has an account. Sign in instead.",
  "auth/weak-password": "Use a password with at least 6 characters.",
  "auth/too-many-requests": "Too many attempts. Wait a minute and try again.",
  "auth/network-request-failed": "Can't reach the sign-in service. Check your connection.",
  "auth/user-disabled": "This account has been turned off.",
};

// ---------- Helpers ----------
function showMessage(text, isSuccess = false) {
  message.textContent = text;
  message.classList.toggle("is-success", isSuccess);
  message.hidden = false;
}

function clearMessage() {
  message.hidden = true;
  message.textContent = "";
}

function setBusy(busy) {
  submit.disabled = busy;
  submit.textContent = busy ? TEXT[mode].busy : TEXT[mode].button;
}

function setMode(next) {
  mode = next;
  const t = TEXT[mode];
  title.textContent = t.title;
  subtitle.textContent = t.subtitle;
  submit.textContent = t.button;
  switchPrompt.textContent = t.prompt;
  switchLink.textContent = t.link;
  password.autocomplete = t.autocomplete;
  forgot.hidden = mode === "signup";
  document.title = `${mode === "signin" ? "Sign in" : "Create account"} · SPACE`;
  clearMessage();
}

// ---------- Sign in / sign up ----------
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearMessage();

  if (!email.value.trim() || !password.value) {
    showMessage("Enter your email and password.");
    return;
  }

  setBusy(true);
  try {
    const signInOrUp = mode === "signin" ? signInWithEmailAndPassword : createUserWithEmailAndPassword;
    const credential = await signInOrUp(auth, email.value.trim(), password.value);
    const idToken = await credential.user.getIdToken();

    const response = await fetch("/session", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ idToken, remember: remember.checked }),
    });
    await signOut(auth); // Flask's session takes over from here
    const data = await response.json();

    if (!response.ok) {
      showMessage(data.error || "Sign-in failed. Try again.");
      setBusy(false);
      return;
    }
    window.location.assign(data.redirect);
  } catch (error) {
    showMessage(ERRORS[error.code] || "Something went wrong. Try again.");
    setBusy(false);
  }
});

// ---------- Switch between sign in and create account ----------
switchLink.addEventListener("click", (event) => {
  event.preventDefault();
  setMode(mode === "signin" ? "signup" : "signin");
  email.focus();
});

// ---------- Forgot password ----------
forgot.addEventListener("click", async (event) => {
  event.preventDefault();
  if (!email.value.trim()) {
    showMessage("Enter your email above, then click Forgot password? again.");
    email.focus();
    return;
  }
  try {
    await sendPasswordResetEmail(auth, email.value.trim());
  } catch (error) {
    if (error.code === "auth/invalid-email") {
      showMessage(ERRORS["auth/invalid-email"]);
      return;
    }
  }
  // Same message either way, so the page doesn't reveal which emails have accounts
  showMessage("If that email has an account, a reset link is on its way.", true);
});

// ---------- Show / hide password ----------
toggle.addEventListener("click", () => {
  const showing = password.type === "text";
  password.type = showing ? "password" : "text";
  toggle.setAttribute("aria-pressed", String(!showing));
  toggle.setAttribute("aria-label", showing ? "Show password" : "Hide password");
});
