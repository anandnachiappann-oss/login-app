// form-validate.js - light client-side validation
document.addEventListener("DOMContentLoaded", function () {
  const signup = document.getElementById("signup-form");
  if (signup) {
    signup.addEventListener("submit", function (e) {
      const username = document.getElementById("username").value.trim();
      const email = document.getElementById("email").value.trim();
      const password = document.getElementById("password").value;

      const uRe = /^[A-Za-z0-9_]{3,30}$/;
      const eRe = /^[^@]+@[^@]+\.[^@]+$/;

      let errors = [];
      if (!uRe.test(username)) errors.push("Username must be 3–30 chars (letters, numbers, underscore).");
      if (!eRe.test(email)) errors.push("Please enter a valid email.");
      if (!password || password.length < 8) errors.push("Password must be at least 8 characters.");

      if (errors.length) {
        e.preventDefault();
        alert(errors.join("\n"));
      }
    }, { passive: false });
  }

  const login = document.getElementById("login-form");
  if (login) {
    login.addEventListener("submit", function (e) {
      const u = document.getElementById("email_or_username").value.trim();
      const p = document.getElementById("login-password").value;
      if (!u || !p) {
        e.preventDefault();
        alert("Please fill both fields.");
      }
    }, { passive: false });
  }
});
