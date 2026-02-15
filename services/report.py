from datetime import datetime
from database import get_db


def get_report_data(username, from_date=None, to_date=None):
    # returns report data for the given date range

    # ---------- DATE HANDLING ----------
    if from_date:
        from_date = from_date.strip()
    if to_date:
        to_date = to_date.strip()

    date_filter = ""
    params = [username]

    if from_date and to_date:
        date_filter = "AND date BETWEEN ? AND ?"
        params.extend([from_date, to_date])

    # ---------- DATABASE ----------
    with get_db() as db:

        # ===== SUMMARY CARDS =====
        total_income = db.execute(
            f"""
            SELECT IFNULL(SUM(amount), 0)
            FROM income
            WHERE username=? {date_filter}
            """,
            params
        ).fetchone()[0]

        total_expense = db.execute(
            f"""
            SELECT IFNULL(SUM(amount), 0)
            FROM expense
            WHERE username=? {date_filter}
            """,
            params
        ).fetchone()[0]

        net_savings = total_income - total_expense

        avg_daily_expense = db.execute(
            f"""
            SELECT IFNULL(AVG(daily_total), 0)
            FROM (
                SELECT date, SUM(amount) AS daily_total
                FROM expense
                WHERE username=? {date_filter}
                GROUP BY date
            )
            """,
            params
        ).fetchone()[0]

        # ===== SAVINGS RATE =====
        if total_income > 0:
            savings_rate = round((net_savings / total_income) * 100, 1)
        else:
            savings_rate = 0

        # ===== CATEGORY-WISE EXPENSE =====
        category_rows = db.execute(
            f"""
            SELECT category, SUM(amount) AS total
            FROM expense
            WHERE username=? {date_filter}
            GROUP BY category
            ORDER BY total DESC
            """,
            params
        ).fetchall()

        category_amounts = {}
        category_percentages = {}

        for row in category_rows:
            category_amounts[row["category"]] = row["total"]

        for cat, amt in category_amounts.items():
            if total_expense > 0:
                category_percentages[cat] = round((amt / total_expense) * 100, 2)
            else:
                category_percentages[cat] = 0

        # ===== INCOME CATEGORY BREAKDOWN =====
        income_category_rows = db.execute(
            f"""
            SELECT category, SUM(amount) AS total
            FROM income
            WHERE username=? {date_filter}
            GROUP BY category
            ORDER BY total DESC
            """,
            params
        ).fetchall()

        income_category_amounts = {}
        income_category_percentages = {}

        for row in income_category_rows:
            cat_name = row["category"] or "Uncategorized"
            income_category_amounts[cat_name] = row["total"]

        for cat, amt in income_category_amounts.items():
            if total_income > 0:
                income_category_percentages[cat] = round((amt / total_income) * 100, 2)
            else:
                income_category_percentages[cat] = 0

        # ===== TOP SPENDING CATEGORIES =====
        top_categories = category_rows[:5]

        # ===== DAILY EXPENSE TREND =====
        trend_rows = db.execute(
            f"""
            SELECT date, SUM(amount) AS total
            FROM expense
            WHERE username=? {date_filter}
            GROUP BY date
            ORDER BY date ASC
            """,
            params
        ).fetchall()

        daily_expense_trend = [
            {"date": row["date"], "amount": round(row["total"], 2)}
            for row in trend_rows
        ]

        # ===== FIXED VS DAILY SPLIT =====
        expense_split = db.execute(
            f"""
            SELECT expense_type, IFNULL(SUM(amount), 0) AS total
            FROM expense
            WHERE username=? {date_filter}
            GROUP BY expense_type
            """,
            params
        ).fetchall()

        fixed_vs_daily = {
            row["expense_type"]: row["total"]
            for row in expense_split
        }

        # ===== DAILY LIMIT ANALYSIS =====
        limit_row = db.execute(
            "SELECT amount FROM daily_limit WHERE username=?",
            (username,)
        ).fetchone()

        daily_limit = limit_row["amount"] if limit_row else 0

        daily_expenses = db.execute(
            f"""
            SELECT date, SUM(amount) AS total
            FROM expense
            WHERE username=?
              AND expense_type='DAILY'
              {date_filter}
            GROUP BY date
            """,
            params
        ).fetchall()

        days_analyzed = len(daily_expenses)
        days_crossed = 0
        max_overspend = 0

        for row in daily_expenses:
            if daily_limit > 0 and row["total"] > daily_limit:
                days_crossed += 1
                overspend = row["total"] - daily_limit
                max_overspend = max(max_overspend, overspend)

        safe_days = max(days_analyzed - days_crossed, 0)

    # ---------- FINAL RESPONSE ----------
    return {
        # Summary
        "total_income": round(total_income, 2),
        "total_expense": round(total_expense, 2),
        "net_savings": round(net_savings, 2),
        "avg_daily_expense": round(avg_daily_expense, 2),
        "savings_rate": savings_rate,

        # Expense category analysis
        "category_amounts": category_amounts,
        "category_percentages": category_percentages,

        # Income category analysis
        "income_category_amounts": income_category_amounts,
        "income_category_percentages": income_category_percentages,

        # Top categories
        "top_categories": top_categories,

        # Daily expense trend (for line chart)
        "daily_expense_trend": daily_expense_trend,

        # Daily limit analysis
        "days_analyzed": days_analyzed,
        "days_crossed": days_crossed,
        "safe_days": safe_days,
        "max_overspend": round(max_overspend, 2),

        # Fixed vs Daily
        "fixed_vs_daily": fixed_vs_daily
    }
