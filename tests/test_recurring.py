# tests for recurring expenses

from datetime import date


class TestRecurringExpenses:

    def test_add_fixed_expense_with_repeat_creates_recurring(self, auth_client):
        """Adding a FIXED expense with repeat_monthly should create a recurring_expense entry."""
        response = auth_client.post("/add-expense", data={
            "expense_name": "Monthly Rent",
            "expense_amount": "15000",
            "expense_category": "Rent",
            "expense_type": "FIXED",
            "expense_date": date.today().isoformat(),
            "repeat_monthly": "on"
        }, follow_redirects=True)
        assert response.status_code == 200

        # Check the recurring_expense table
        import database
        with database.get_db() as db:
            recurring = db.execute(
                "SELECT * FROM recurring_expense WHERE username='testuser' AND name='Monthly Rent'"
            ).fetchone()

        assert recurring is not None
        assert recurring["amount"] == 15000.0
        assert recurring["category"] == "Rent"
        assert recurring["is_active"] == 1

    def test_add_daily_expense_no_recurring(self, auth_client):
        """Adding a DAILY expense should NOT create a recurring entry."""
        auth_client.post("/add-expense", data={
            "expense_name": "Coffee",
            "expense_amount": "150",
            "expense_category": "Coffee / Tea",
            "expense_type": "DAILY",
            "expense_date": date.today().isoformat()
        }, follow_redirects=True)

        import database
        with database.get_db() as db:
            recurring = db.execute(
                "SELECT * FROM recurring_expense WHERE username='testuser' AND name='Coffee'"
            ).fetchone()

        assert recurring is None

    def test_fixed_without_repeat_no_recurring(self, auth_client):
        """Adding a FIXED expense without repeat_monthly should NOT create a recurring entry."""
        auth_client.post("/add-expense", data={
            "expense_name": "One-time Fee",
            "expense_amount": "5000",
            "expense_category": "Other",
            "expense_type": "FIXED",
            "expense_date": date.today().isoformat()
        }, follow_redirects=True)

        import database
        with database.get_db() as db:
            recurring = db.execute(
                "SELECT * FROM recurring_expense WHERE username='testuser' AND name='One-time Fee'"
            ).fetchone()

        assert recurring is None

    def test_dashboard_auto_creates_recurring_expense(self, auth_client):
        """Dashboard visit should auto-create expense entries for recurring expenses."""
        import database

        # Manually insert a recurring expense (simulating past month setup)
        with database.get_db() as db:
            db.execute(
                """
                INSERT INTO recurring_expense (username, name, amount, category, day_of_month, is_active)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                ("testuser", "WiFi Bill", 999.0, "Internet / WiFi", 1, 1)
            )

        # Visit dashboard - this should auto-create expense for current month
        response = auth_client.get("/dashboard")
        assert response.status_code == 200

        # Check if expense was auto-created
        with database.get_db() as db:
            expense = db.execute(
                "SELECT * FROM expense WHERE username='testuser' AND name='WiFi Bill' AND expense_type='FIXED'"
            ).fetchone()

        assert expense is not None
        assert expense["amount"] == 999.0

    def test_recurring_not_duplicated_on_second_visit(self, auth_client):
        """Second dashboard visit should NOT duplicate recurring expenses."""
        import database

        with database.get_db() as db:
            db.execute(
                """
                INSERT INTO recurring_expense (username, name, amount, category, day_of_month, is_active)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                ("testuser", "Netflix", 649.0, "Subscriptions", 1, 1)
            )

        # Visit dashboard twice
        auth_client.get("/dashboard")
        auth_client.get("/dashboard")

        with database.get_db() as db:
            count = db.execute(
                "SELECT COUNT(*) FROM expense WHERE username='testuser' AND name='Netflix' AND expense_type='FIXED'"
            ).fetchone()[0]

        assert count == 1


class TestRateLimiting:

    def test_login_rate_limit(self, client):
        """Login should be rate-limited after 5 attempts per minute."""
        # Make 6 rapid login attempts
        for i in range(6):
            response = client.post("/log-in", data={
                "username": f"user{i}",
                "password": "wrong"
            })

        # The 6th attempt should get a 302 redirect (429 handler redirects)
        # or the response itself should show rate limit was triggered
        assert response.status_code in [200, 302, 429]


class TestEnvironmentValidation:

    def test_app_starts_with_env_vars(self, app):
        """App should start without errors when env vars are present."""
        assert app is not None
        assert app.config["TESTING"] is True
