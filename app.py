# Finzy - Personal Finance Tracker

import os
import sys
from datetime import date

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, session, jsonify, send_file
)
from dotenv import load_dotenv

import database
from services.finance import get_dashboard_data
from services.report import get_report_data
from services.report_pdf import generate_report_pdf
from ai_service import get_ai_response
from routes.auth import auth_bp, login_required

load_dotenv()


# ---- Environment Validation ----
def validate_env():
    """Check that critical environment variables are set on startup."""
    missing = []

    if not os.getenv("GROQ_API_KEY"):
        missing.append("GROQ_API_KEY")

    secret = os.getenv("SECRET_KEY", "change-me-in-production")
    if secret == "change-me-in-production":
        print("\033[33m[WARNING] SECRET_KEY is using the default value. Set a unique key in .env for production.\033[0m")

    if missing:
        print(f"\033[31m[ERROR] Missing environment variable(s): {', '.join(missing)}\033[0m")
        print("\033[31m         AI features will not work. Add them to your .env file.\033[0m")
    else:
        print("\033[32m[OK] Environment variables loaded successfully.\033[0m")


validate_env()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-me-in-production")

# CSRF protection
from flask_wtf.csrf import CSRFProtect
csrf = CSRFProtect(app)

# Rate limiting
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=[],
    storage_uri="memory://"
)

database.init_db()

app.register_blueprint(auth_bp)

# Apply rate limits to auth routes (prevents brute force)
limiter.limit("5 per minute", methods=["POST"])(app.view_functions["auth.log_in"])
limiter.limit("5 per minute", methods=["POST"])(app.view_functions["auth.sign_up"])


# Custom 429 error handler
@app.errorhandler(429)
def rate_limit_exceeded(e):
    flash("Too many attempts. Please wait a minute and try again.")
    return redirect(request.referrer or url_for("auth.log_in"))


# make username available in all templates
@app.context_processor
def inject_user():
    return dict(username=session.get("user"))



# ---- Dashboard ----
@app.route("/dashboard")
@login_required
def dashboard():
    data = get_dashboard_data(session["user"])
    return render_template("dashboard.html", **data)



# ---- Daily Limit ----
@app.route("/set-limit", methods=["POST"])
@login_required
def set_limit():
    try:
        limit_amount = float(request.form["daily_limit"])
        if limit_amount <= 0:
            raise ValueError
    except (ValueError, KeyError):
        flash("Daily limit must be a positive number")
        return redirect(url_for("add_income"))

    with database.get_db() as db:
        db.execute(
            """
            INSERT INTO daily_limit (username, amount)
            VALUES (?, ?)
            ON CONFLICT(username)
            DO UPDATE SET amount=excluded.amount
            """,
            (session["user"], limit_amount)
        )

    flash("Daily limit updated successfully")
    return redirect(url_for("dashboard"))



# ---- Income routes ----
@app.route("/view-income")
@login_required
def view_income():
    with database.get_db() as db:
        incomes = db.execute(
            "SELECT * FROM income WHERE username=? ORDER BY date DESC, id DESC",
            (session["user"],)
        ).fetchall()

    return render_template("income.html", incomes=incomes)


@app.route("/add-income", methods=["GET", "POST"])
@login_required
def add_income():
    if request.method == "POST":
        name = request.form.get("income_name", "").strip()
        amount_str = request.form.get("income_amount", "0")
        category = request.form.get("income_category", "Other").strip()
        income_date = request.form.get("income_date", date.today().isoformat())

        if not name:
            flash("Description is required")
            return redirect(url_for("add_income"))

        try:
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError
        except ValueError:
            flash("Amount must be a positive number")
            return redirect(url_for("add_income"))

        with database.get_db() as db:
            db.execute(
                """
                INSERT INTO income (username, name, amount, category, date)
                VALUES (?, ?, ?, ?, ?)
                """,
                (session["user"], name, amount, category, income_date)
            )

        flash("Income added successfully")
        return redirect(url_for("view_income"))

    return render_template("add_income.html", today=date.today().isoformat())


@app.route("/edit-income/<int:income_id>", methods=["GET", "POST"])
@login_required
def edit_income(income_id):
    with database.get_db() as db:
        income = db.execute(
            "SELECT * FROM income WHERE id=? AND username=?",
            (income_id, session["user"])
        ).fetchone()

    if not income:
        flash("Income record not found")
        return redirect(url_for("view_income"))

    if request.method == "POST":
        with database.get_db() as db:
            db.execute(
                """
                UPDATE income
                SET name=?, amount=?, category=?, date=?
                WHERE id=? AND username=?
                """,
                (
                    request.form["income_name"],
                    float(request.form["income_amount"]),
                    request.form["income_category"],
                    request.form["income_date"],
                    income_id,
                    session["user"]
                )
            )

        flash("Income updated successfully")
        return redirect(url_for("view_income"))

    return render_template("edit_income.html", income=income)


@app.route("/delete-income/<int:income_id>", methods=["POST"])
@login_required
def delete_income(income_id):
    with database.get_db() as db:
        db.execute(
            "DELETE FROM income WHERE id=? AND username=?",
            (income_id, session["user"])
        )

    flash("Income deleted")
    return redirect(url_for("view_income"))



# ---- Expense routes ----
@app.route("/view-expense")
@login_required
def view_expense():
    with database.get_db() as db:
        expenses = db.execute(
            "SELECT * FROM expense WHERE username=? ORDER BY date DESC, id DESC",
            (session["user"],)
        ).fetchall()

    return render_template("expense.html", expenses=expenses)


@app.route("/add-expense", methods=["GET", "POST"])
@login_required
def add_expense():
    if request.method == "POST":
        name = request.form.get("expense_name", "").strip()
        amount_str = request.form.get("expense_amount", "0")
        category = request.form.get("expense_category", "Other").strip()
        expense_type = request.form.get("expense_type", "DAILY")
        expense_date = request.form.get("expense_date", date.today().isoformat())
        repeat_monthly = request.form.get("repeat_monthly") == "on"

        if not name:
            flash("Description is required")
            return redirect(url_for("add_expense"))

        try:
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError
        except ValueError:
            flash("Amount must be a positive number")
            return redirect(url_for("add_expense"))

        with database.get_db() as db:
            db.execute(
                """
                INSERT INTO expense (username, name, amount, category, expense_type, date)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (session["user"], name, amount, category, expense_type, expense_date)
            )

            # if FIXED + repeat monthly, also save as recurring
            if expense_type == "FIXED" and repeat_monthly:
                try:
                    day = int(expense_date.split("-")[2])
                except (IndexError, ValueError):
                    day = 1

                db.execute(
                    """
                    INSERT INTO recurring_expense (username, name, amount, category, day_of_month)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (session["user"], name, amount, category, day)
                )

        flash("Expense added successfully")
        return redirect(url_for("view_expense"))

    return render_template("add_expense.html", today=date.today().isoformat())


@app.route("/edit-expense/<int:expense_id>", methods=["GET", "POST"])
@login_required
def edit_expense(expense_id):
    with database.get_db() as db:
        expense = db.execute(
            "SELECT * FROM expense WHERE id=? AND username=?",
            (expense_id, session["user"])
        ).fetchone()

    if not expense:
        flash("Expense record not found")
        return redirect(url_for("view_expense"))

    if request.method == "POST":
        with database.get_db() as db:
            db.execute(
                """
                UPDATE expense
                SET name=?, amount=?, category=?, expense_type=?, date=?
                WHERE id=? AND username=?
                """,
                (
                    request.form["expense_name"],
                    float(request.form["expense_amount"]),
                    request.form["expense_category"],
                    request.form["expense_type"],
                    request.form["expense_date"],
                    expense_id,
                    session["user"]
                )
            )

        flash("Expense updated successfully")
        return redirect(url_for("view_expense"))

    return render_template("edit_expense.html", expense=expense)


@app.route("/delete-expense/<int:expense_id>", methods=["POST"])
@login_required
def delete_expense(expense_id):
    with database.get_db() as db:
        db.execute(
            "DELETE FROM expense WHERE id=? AND username=?",
            (expense_id, session["user"])
        )

    flash("Expense deleted")
    return redirect(url_for("view_expense"))



# ---- Reports ----
@app.route("/report")
@login_required
def report():
    from_date = request.args.get("from_date", "").strip()
    to_date = request.args.get("to_date", "").strip()

    report_data = None
    if from_date and to_date:
        report_data = get_report_data(session["user"], from_date, to_date)

    return render_template("report.html", report=report_data)


@app.route("/report/pdf")
@login_required
def report_pdf():
    # generate and download PDF report
    from_date = request.args.get("from_date", "").strip()
    to_date = request.args.get("to_date", "").strip()

    if not from_date or not to_date:
        flash("Please select a date range first")
        return redirect(url_for("report"))

    report_data = get_report_data(session["user"], from_date, to_date)
    pdf_bytes = generate_report_pdf(report_data, from_date, to_date, session["user"])

    from io import BytesIO
    return send_file(
        BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"Finzy_Report_{from_date}_to_{to_date}.pdf"
    )



# ---- Finzy AI ----
@app.route("/finzy-ai")
@login_required
def finzy_ai():
    return render_template("finzy.html")


@app.route("/api/finzy-chat", methods=["POST"])
@login_required
def finzy_chat_api():
    # handle chat message from frontend
    data = request.get_json(silent=True)
    if not data or not data.get("message", "").strip():
        return jsonify({"error": "Message is required"}), 400

    user_message = data["message"].strip()
    reply = get_ai_response(session["user"], user_message)
    return jsonify({"reply": reply})



# ---- Run ----
if __name__ == "__main__":
    app.run(debug=True)
