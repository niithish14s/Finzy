from datetime import date
from database import get_db


def process_recurring_expenses(username):
    """Check for active recurring expenses and auto-create entries for the current month."""
    today = date.today()
    month_start = today.replace(day=1).isoformat()
    month_end = today.isoformat()
    auto_created = []

    with get_db() as db:
        recurring = db.execute(
            "SELECT * FROM recurring_expense WHERE username=? AND is_active=1",
            (username,)
        ).fetchall()

        for item in recurring:
            # check if expense already exists for this month
            existing = db.execute(
                """
                SELECT id FROM expense
                WHERE username=? AND name=? AND date BETWEEN ? AND ?
                  AND expense_type='FIXED'
                """,
                (username, item["name"], month_start, month_end)
            ).fetchone()

            if not existing:
                expense_date = today.isoformat()
                db.execute(
                    """
                    INSERT INTO expense (username, name, amount, category, expense_type, date)
                    VALUES (?, ?, ?, ?, 'FIXED', ?)
                    """,
                    (username, item["name"], item["amount"], item["category"], expense_date)
                )
                auto_created.append({
                    "name": item["name"],
                    "amount": item["amount"]
                })

    return auto_created


def get_dashboard_data(username):
    # gets all the financial data needed for the dashboard page

    # process recurring expenses first
    recurring_notifications = process_recurring_expenses(username)

    today = date.today()
    today_str = today.isoformat()

    # MONTH RANGE (IMPORTANT FIX)
    month_start = today.replace(day=1).isoformat()
    month_end = today_str

    with get_db() as db:

        # TOTAL INCOME (CURRENT MONTH)
        total_income = db.execute(
            """
            SELECT IFNULL(SUM(amount), 0)
            FROM income
            WHERE username=?
              AND date BETWEEN ? AND ?
            """,
            (username, month_start, month_end)
        ).fetchone()[0]

        # TOTAL EXPENSE (CURRENT MONTH)
        total_expense = db.execute(
            """
            SELECT IFNULL(SUM(amount), 0)
            FROM expense
            WHERE username=?
              AND date BETWEEN ? AND ?
            """,
            (username, month_start, month_end)
        ).fetchone()[0]

        # TODAY DAILY EXPENSE ONLY (UNCHANGED)
        today_expense = db.execute(
            """
            SELECT IFNULL(SUM(amount), 0)
            FROM expense
            WHERE username=?
              AND date=?
              AND expense_type='DAILY'
            """,
            (username, today_str)
        ).fetchone()[0]

        # DAILY LIMIT
        limit_row = db.execute(
            "SELECT amount FROM daily_limit WHERE username=?",
            (username,)
        ).fetchone()

        daily_limit = limit_row["amount"] if limit_row else 0

        # RECENT EXPENSES (ALL TIME – LAST 5)
        recent_expenses = db.execute(
            """
            SELECT name, amount, date
            FROM expense
            WHERE username=?
            ORDER BY id DESC
            LIMIT 5
            """,
            (username,)
        ).fetchall()

        # RECENT INCOMES (ALL TIME – LAST 5)
        recent_incomes = db.execute(
            """
            SELECT name, amount, date
            FROM income
            WHERE username=?
            ORDER BY id DESC
            LIMIT 5
            """,
            (username,)
        ).fetchall()

    # MONTHLY BALANCE
    remaining_balance = total_income - total_expense

    # DAILY LIMIT CALCULATION (UNCHANGED)
    if daily_limit > 0:
        today_remaining = max(daily_limit - today_expense, 0)
        exceeded_amount = max(today_expense - daily_limit, 0)
        limit_warning = today_expense > daily_limit
    else:
        today_remaining = 0
        exceeded_amount = 0
        limit_warning = False

    return {
        "total_income": total_income,
        "today_expense": today_expense,
        "remaining": remaining_balance,
        "daily_limit": daily_limit,
        "today_remaining": today_remaining,
        "exceeded_amount": exceeded_amount,
        "limit_warning": limit_warning,
        "recent_expenses": recent_expenses,
        "recent_incomes": recent_incomes,
        "recurring_notifications": recurring_notifications
    }
