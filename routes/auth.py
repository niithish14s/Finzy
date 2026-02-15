# Authentication routes - signup, login, logout

import sqlite3
from functools import wraps

from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, session
)
from werkzeug.security import generate_password_hash, check_password_hash



import database

# Blueprint setup
auth_bp = Blueprint("auth", __name__)



# redirect to login if not logged in
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user" not in session:
            flash("Please log in to continue")
            return redirect(url_for("auth.log_in"))
        return f(*args, **kwargs)
    return decorated


# ---- Routes ----
@auth_bp.route("/")
def home():
    if "user" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("auth.log_in"))


@auth_bp.route("/sign-up", methods=["GET", "POST"])
def sign_up():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        # Validation
        if not username or not email or not password:
            flash("All fields are required")
            return redirect(url_for("auth.sign_up"))

        if len(password) < 6:
            flash("Password must be at least 6 characters")
            return redirect(url_for("auth.sign_up"))

        if password != confirm:
            flash("Passwords do not match")
            return redirect(url_for("auth.sign_up"))

        hashed = generate_password_hash(password)

        try:
            with database.get_db() as db:
                db.execute(
                    "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                    (username, email, hashed)
                )
            flash("Account created! Please log in.")
            return redirect(url_for("auth.log_in"))
        except sqlite3.IntegrityError:
            flash("Username or email already exists")

    return render_template("sign_up.html")


@auth_bp.route("/log-in", methods=["GET", "POST"])
def log_in():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        with database.get_db() as db:
            user = db.execute(
                "SELECT * FROM users WHERE username=?",
                (username,)
            ).fetchone()

        if not user or not check_password_hash(user["password"], password):
            flash("Invalid username or password")
            return redirect(url_for("auth.log_in"))

        session["user"] = user["username"]
        return redirect(url_for("dashboard"))

    return render_template("log_in.html")


@auth_bp.route("/logout")
def logout():
    session.pop("user", None)
    flash("You have been logged out")
    return redirect(url_for("auth.log_in"))
