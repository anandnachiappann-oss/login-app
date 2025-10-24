# app.py
import re
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, session, g
import bcrypt
import os

DB_PATH = "users.db"
SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key-change-me")

app = Flask(__name__)
app.secret_key = SECRET_KEY
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# -------------------------
# DB helper
# -------------------------
def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DB_PATH)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db:
        db.close()

# -------------------------
# Validation helpers
# -------------------------
EMAIL_RE = re.compile(r"^[^@]+@[^@]+\.[^@]+$")
USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,30}$")  # letters, numbers, underscore

def validate_signup(username: str, email: str, password: str):
    errors = []
    if not username or not USERNAME_RE.match(username):
        errors.append("Username must be 3–30 chars; letters, numbers or underscore only.")
    if not email or not EMAIL_RE.match(email):
        errors.append("Enter a valid email address.")
    if not password or len(password) < 8:
        errors.append("Password must be at least 8 characters.")
    return errors

# -------------------------
# Routes
# -------------------------
@app.route("/")
def index():
    if session.get("user"):
        return redirect(url_for("welcome"))
    return redirect(url_for("login"))

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        errors = validate_signup(username, email, password)
        if errors:
            for e in errors:
                flash(e, "error")
            return render_template("signup.html", username=username, email=email)

        # Hash password with bcrypt
        password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

        db = get_db()
        try:
            db.execute(
                "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
                (username, email, password_hash)
            )
            db.commit()
        except sqlite3.IntegrityError as e:
            # Unique constraint violation
            msg = str(e).lower()
            if "username" in msg:
                flash("Username already taken.", "error")
            elif "email" in msg:
                flash("Email already registered.", "error")
            else:
                flash("Database error: could not create user.", "error")
            return render_template("signup.html", username=username, email=email)
        flash("Signup successful. Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("signup.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email_or_username = request.form.get("email_or_username", "").strip()
        password = request.form.get("password", "")

        if not email_or_username or not password:
            flash("Please fill both fields.", "error")
            return render_template("login.html", email_or_username=email_or_username)

        db = get_db()
        # try finding by email, if not found try by username
        user = db.execute(
            "SELECT * FROM users WHERE email = ? COLLATE NOCASE", (email_or_username.lower(),)
        ).fetchone()
        if not user:
            user = db.execute(
                "SELECT * FROM users WHERE username = ?", (email_or_username,)
            ).fetchone()

        if not user:
            flash("Invalid credentials.", "error")
            return render_template("login.html", email_or_username=email_or_username)

        stored_hash = user["password_hash"]
        if bcrypt.checkpw(password.encode("utf-8"), stored_hash.encode("utf-8")):
            # auth success
            session.clear()
            session["user"] = {"id": user["id"], "username": user["username"], "email": user["email"]}
            flash(f"Welcome back, {user['username']}!", "success")
            return redirect(url_for("welcome"))
        else:
            flash("Invalid credentials.", "error")
            return render_template("login.html", email_or_username=email_or_username)

    return render_template("login.html")

@app.route("/welcome")
def welcome():
    if not session.get("user"):
        return redirect(url_for("login"))
    user = session["user"]
    return render_template("welcome.html", username=user["username"])

@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out.", "info")
    return redirect(url_for("login"))

# -------------------------
# Run
# -------------------------
if __name__ == "__main__":
    # create DB file and table if not exists (helpful for quick start)
    import pathlib
    if not pathlib.Path(DB_PATH).exists():
        print("DB not found — creating and initializing.")
        import init_db
        init_db.init_db()
    app.run(debug=True, host="127.0.0.1", port=5000)
