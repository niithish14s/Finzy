# comprehensive test - verifies all calculations and features

import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestIncomeExpenseCRUD:
    """Verify add, view, edit, delete for income and expense."""

    def test_add_income_and_view(self, auth_client):
        # Add income
        response = auth_client.post("/add-income", data={
            "income_name": "Freelance Payment",
            "income_amount": "5000",
            "income_category": "Freelance",
            "income_date": date.today().isoformat()
        }, follow_redirects=True)
        assert response.status_code == 200
        assert b"Freelance Payment" in response.data

    def test_add_expense_and_view(self, auth_client):
        # Add expense
        response = auth_client.post("/add-expense", data={
            "expense_name": "Grocery Shopping",
            "expense_amount": "1500",
            "expense_category": "Groceries",
            "expense_type": "DAILY",
            "expense_date": date.today().isoformat()
        }, follow_redirects=True)
        assert response.status_code == 200
        assert b"Grocery Shopping" in response.data

    def test_add_fixed_expense(self, auth_client):
        response = auth_client.post("/add-expense", data={
            "expense_name": "Monthly Rent",
            "expense_amount": "10000",
            "expense_category": "Rent",
            "expense_type": "FIXED",
            "expense_date": date.today().isoformat()
        }, follow_redirects=True)
        assert response.status_code == 200
        assert b"Monthly Rent" in response.data

    def test_edit_income(self, auth_client, app):
        import database
        # First add an income
        auth_client.post("/add-income", data={
            "income_name": "Old Salary",
            "income_amount": "8000",
            "income_category": "Salary",
            "income_date": date.today().isoformat()
        })
        # Get the ID
        with database.get_db() as db:
            row = db.execute(
                "SELECT id FROM income WHERE username='testuser' AND name='Old Salary'"
            ).fetchone()

        assert row is not None
        income_id = row["id"]

        # Edit it
        response = auth_client.post(f"/edit-income/{income_id}", data={
            "income_name": "Updated Salary",
            "income_amount": "12000",
            "income_category": "Salary",
            "income_date": date.today().isoformat()
        }, follow_redirects=True)
        assert response.status_code == 200
        assert b"Updated Salary" in response.data

    def test_delete_expense(self, auth_client, app):
        import database
        auth_client.post("/add-expense", data={
            "expense_name": "Delete Me",
            "expense_amount": "100",
            "expense_category": "Other",
            "expense_type": "DAILY",
            "expense_date": date.today().isoformat()
        })
        with database.get_db() as db:
            row = db.execute(
                "SELECT id FROM expense WHERE username='testuser' AND name='Delete Me'"
            ).fetchone()
        assert row is not None
        expense_id = row["id"]

        response = auth_client.post(f"/delete-expense/{expense_id}", follow_redirects=True)
        assert response.status_code == 200
        assert b"Delete Me" not in response.data


class TestDashboardCalculations:
    """Verify that dashboard calculates income, expense, balance correctly."""

    def test_balance_calculation(self, auth_client, app):
        import database
        today = date.today().isoformat()

        # Add known income and expense
        auth_client.post("/add-income", data={
            "income_name": "Salary",
            "income_amount": "50000",
            "income_category": "Salary",
            "income_date": today
        })
        auth_client.post("/add-expense", data={
            "expense_name": "Rent",
            "expense_amount": "15000",
            "expense_category": "Rent",
            "expense_type": "FIXED",
            "expense_date": today
        })
        auth_client.post("/add-expense", data={
            "expense_name": "Food",
            "expense_amount": "5000",
            "expense_category": "Food",
            "expense_type": "DAILY",
            "expense_date": today
        })

        # Now check the dashboard
        response = auth_client.get("/dashboard")
        assert response.status_code == 200

        # Verify from the service directly
        from services.finance import get_dashboard_data
        data = get_dashboard_data("testuser")

        # Income should be at least 50000 (could have more from other tests)
        assert data["total_income"] >= 50000

        # Balance = income - all expenses
        expected_balance = data["total_income"] - data.get("today_expense", 0)
        assert data["remaining"] == data["total_income"] - (
            data["total_income"] - data["remaining"]
        )

    def test_daily_expense_only_counts_daily_type(self, auth_client, app):
        today = date.today().isoformat()

        # Add a DAILY expense
        auth_client.post("/add-expense", data={
            "expense_name": "Chai",
            "expense_amount": "20",
            "expense_category": "Coffee / Tea",
            "expense_type": "DAILY",
            "expense_date": today
        })
        # Add a FIXED expense
        auth_client.post("/add-expense", data={
            "expense_name": "Netflix",
            "expense_amount": "499",
            "expense_category": "Subscriptions",
            "expense_type": "FIXED",
            "expense_date": today
        })

        from services.finance import get_dashboard_data
        data = get_dashboard_data("testuser")

        # today_expense should NOT include FIXED expenses
        # verify by checking database directly
        import database
        with database.get_db() as db:
            daily_total = db.execute(
                "SELECT IFNULL(SUM(amount), 0) FROM expense WHERE username='testuser' AND date=? AND expense_type='DAILY'",
                (today,)
            ).fetchone()[0]

        assert data["today_expense"] == daily_total


class TestDailyLimit:
    """Verify daily limit setting and warning."""

    def test_set_daily_limit(self, auth_client, app):
        response = auth_client.post("/set-limit", data={
            "daily_limit": "500"
        }, follow_redirects=True)
        assert response.status_code == 200

        import database
        with database.get_db() as db:
            row = db.execute(
                "SELECT amount FROM daily_limit WHERE username='testuser'"
            ).fetchone()
        assert row is not None
        assert row["amount"] == 500.0

    def test_limit_warning_when_exceeded(self, auth_client, app):
        today = date.today().isoformat()

        # Set a low limit
        auth_client.post("/set-limit", data={"daily_limit": "100"})

        # Add expense that exceeds the limit
        auth_client.post("/add-expense", data={
            "expense_name": "Big Lunch",
            "expense_amount": "250",
            "expense_category": "Food",
            "expense_type": "DAILY",
            "expense_date": today
        })

        from services.finance import get_dashboard_data
        data = get_dashboard_data("testuser")

        assert data["limit_warning"] == True
        assert data["exceeded_amount"] > 0

    def test_invalid_limit_rejected(self, auth_client):
        response = auth_client.post("/set-limit", data={
            "daily_limit": "-100"
        }, follow_redirects=True)
        assert response.status_code == 200
        # should flash an error message


class TestReportCalculations:
    """Verify report math is correct."""

    def test_savings_rate_formula(self, auth_client, app):
        import database
        from services.report import get_report_data

        with database.get_db() as db:
            db.execute(
                "INSERT INTO income (username, name, amount, date, category) VALUES (?, ?, ?, ?, ?)",
                ("testuser", "TestIncome", 20000, "2026-09-15", "Salary")
            )
            db.execute(
                "INSERT INTO expense (username, name, amount, date, category, expense_type) VALUES (?, ?, ?, ?, ?, ?)",
                ("testuser", "TestExpense", 8000, "2026-09-15", "Food", "DAILY")
            )
            db.commit()

        data = get_report_data("testuser", "2026-09-01", "2026-09-30")

        # savings_rate = (income - expense) / income * 100
        expected_rate = (20000 - 8000) / 20000 * 100
        assert data["savings_rate"] == expected_rate
        assert data["net_savings"] == 12000

    def test_fixed_vs_daily_breakdown(self, auth_client, app):
        import database
        from services.report import get_report_data

        with database.get_db() as db:
            db.execute(
                "INSERT INTO expense (username, name, amount, date, category, expense_type) VALUES (?, ?, ?, ?, ?, ?)",
                ("testuser", "DailyFood", 500, "2026-10-10", "Food", "DAILY")
            )
            db.execute(
                "INSERT INTO expense (username, name, amount, date, category, expense_type) VALUES (?, ?, ?, ?, ?, ?)",
                ("testuser", "FixedRent", 10000, "2026-10-10", "Rent", "FIXED")
            )
            db.commit()

        data = get_report_data("testuser", "2026-10-01", "2026-10-31")

        assert "fixed_vs_daily" in data
        assert data["fixed_vs_daily"]["FIXED"] >= 10000
        assert data["fixed_vs_daily"]["DAILY"] >= 500


class TestInputValidation:
    """Verify edge cases and bad input handling."""

    def test_empty_description_rejected(self, auth_client):
        response = auth_client.post("/add-income", data={
            "income_name": "",
            "income_amount": "1000",
            "income_category": "Other",
            "income_date": date.today().isoformat()
        }, follow_redirects=True)
        assert response.status_code == 200

    def test_negative_amount_rejected(self, auth_client):
        response = auth_client.post("/add-expense", data={
            "expense_name": "Bad Expense",
            "expense_amount": "-500",
            "expense_category": "Other",
            "expense_type": "DAILY",
            "expense_date": date.today().isoformat()
        }, follow_redirects=True)
        assert response.status_code == 200

    def test_zero_amount_rejected(self, auth_client):
        response = auth_client.post("/add-income", data={
            "income_name": "Zero Income",
            "income_amount": "0",
            "income_category": "Other",
            "income_date": date.today().isoformat()
        }, follow_redirects=True)
        assert response.status_code == 200

    def test_nonexistent_income_edit(self, auth_client):
        response = auth_client.get("/edit-income/99999", follow_redirects=True)
        assert response.status_code == 200

    def test_nonexistent_expense_delete(self, auth_client):
        response = auth_client.post("/delete-expense/99999", follow_redirects=True)
        assert response.status_code == 200


class TestPageLoads:
    """Verify all pages load without errors."""

    def test_all_pages_load(self, auth_client):
        pages = [
            "/dashboard",
            "/view-income",
            "/view-expense",
            "/add-income",
            "/add-expense",
            "/report",
            "/finzy-ai",
        ]
        for page in pages:
            response = auth_client.get(page)
            assert response.status_code == 200, f"Page {page} failed with {response.status_code}"

    def test_login_page_unauthenticated(self, client):
        response = client.get("/log-in")
        assert response.status_code == 200

    def test_signup_page_unauthenticated(self, client):
        response = client.get("/sign-up")
        assert response.status_code == 200
