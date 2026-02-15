# tests for report data and PDF export

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestReportData:

    def test_report_returns_all_keys(self, auth_client, app):
        from services.report import get_report_data

        data = get_report_data("testuser", "2026-01-01", "2026-12-31")

        expected_keys = [
            "total_income", "total_expense", "net_savings",
            "avg_daily_expense", "savings_rate",
            "category_amounts", "category_percentages",
            "income_category_amounts", "income_category_percentages",
            "top_categories", "daily_expense_trend",
            "days_analyzed", "days_crossed", "safe_days", "max_overspend",
            "fixed_vs_daily"
        ]
        for key in expected_keys:
            assert key in data, f"Missing key: {key}"

    def test_empty_report_returns_zeros(self, auth_client, app):
        from services.report import get_report_data

        data = get_report_data("testuser", "2099-01-01", "2099-12-31")

        assert data["total_income"] == 0
        assert data["total_expense"] == 0
        assert data["net_savings"] == 0
        assert data["savings_rate"] == 0
        assert data["avg_daily_expense"] == 0
        assert data["daily_expense_trend"] == []

    def test_savings_rate_positive(self, auth_client, app):
        from services.report import get_report_data
        import database

        with database.get_db() as db:
            db.execute(
                "INSERT INTO income (username, name, amount, date, category) VALUES (?, ?, ?, ?, ?)",
                ("testuser", "Salary", 10000, "2026-06-15", "Salary")
            )
            db.execute(
                "INSERT INTO expense (username, name, amount, date, category, expense_type) VALUES (?, ?, ?, ?, ?, ?)",
                ("testuser", "Groceries", 3000, "2026-06-15", "Food", "DAILY")
            )
            db.commit()

        data = get_report_data("testuser", "2026-06-01", "2026-06-30")

        assert data["total_income"] == 10000
        assert data["total_expense"] == 3000
        assert data["net_savings"] == 7000
        assert data["savings_rate"] == 70.0

    def test_category_percentages_add_to_100(self, auth_client, app):
        from services.report import get_report_data
        import database

        with database.get_db() as db:
            db.execute(
                "INSERT INTO expense (username, name, amount, date, category, expense_type) VALUES (?, ?, ?, ?, ?, ?)",
                ("testuser", "Food", 500, "2026-07-10", "Food", "DAILY")
            )
            db.execute(
                "INSERT INTO expense (username, name, amount, date, category, expense_type) VALUES (?, ?, ?, ?, ?, ?)",
                ("testuser", "Travel", 300, "2026-07-10", "Transport", "DAILY")
            )
            db.commit()

        data = get_report_data("testuser", "2026-07-01", "2026-07-31")

        total_pct = sum(data["category_percentages"].values())
        assert abs(total_pct - 100.0) < 0.1

    def test_daily_trend_sorted_by_date(self, auth_client, app):
        from services.report import get_report_data
        import database

        with database.get_db() as db:
            db.execute(
                "INSERT INTO expense (username, name, amount, date, category, expense_type) VALUES (?, ?, ?, ?, ?, ?)",
                ("testuser", "Late", 100, "2026-08-20", "Food", "DAILY")
            )
            db.execute(
                "INSERT INTO expense (username, name, amount, date, category, expense_type) VALUES (?, ?, ?, ?, ?, ?)",
                ("testuser", "Early", 200, "2026-08-05", "Food", "DAILY")
            )
            db.commit()

        data = get_report_data("testuser", "2026-08-01", "2026-08-31")

        trend = data["daily_expense_trend"]
        assert len(trend) >= 2
        dates = [t["date"] for t in trend]
        assert dates == sorted(dates)


class TestPDFExport:

    def test_pdf_generates_bytes(self, auth_client, app):
        from services.report import get_report_data
        from services.report_pdf import generate_report_pdf

        data = get_report_data("testuser", "2026-01-01", "2026-12-31")
        pdf_bytes = generate_report_pdf(data, "2026-01-01", "2026-12-31", "testuser")

        assert isinstance(pdf_bytes, bytes)
        assert len(pdf_bytes) > 0

    def test_pdf_starts_with_header(self, auth_client, app):
        from services.report import get_report_data
        from services.report_pdf import generate_report_pdf

        data = get_report_data("testuser", "2026-01-01", "2026-12-31")
        pdf_bytes = generate_report_pdf(data, "2026-01-01", "2026-12-31", "testuser")

        assert pdf_bytes[:5] == b"%PDF-"

    def test_pdf_route_requires_dates(self, auth_client):
        response = auth_client.get("/report/pdf")
        assert response.status_code == 302


class TestReportPage:

    def test_report_page_loads(self, auth_client):
        response = auth_client.get("/report")
        assert response.status_code == 200
        assert b"Financial Reports" in response.data

    def test_report_with_dates(self, auth_client):
        response = auth_client.get("/report?from_date=2026-01-01&to_date=2026-12-31")
        assert response.status_code == 200

    def test_report_presets_present(self, auth_client):
        response = auth_client.get("/report")
        assert b"This Month" in response.data
        assert b"Last Month" in response.data
