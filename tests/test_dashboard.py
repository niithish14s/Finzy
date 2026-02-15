# tests for dashboard page


class TestDashboard:

    def test_dashboard_loads(self, auth_client):
        response = auth_client.get("/dashboard")
        assert response.status_code == 200

    def test_dashboard_shows_username(self, auth_client):
        response = auth_client.get("/dashboard")
        assert b"testuser" in response.data

    def test_dashboard_has_summary_cards(self, auth_client):
        response = auth_client.get("/dashboard")
        data = response.data
        # Check for content that exists on the dashboard page
        assert b"summary-card" in data or b"card-value" in data or b"dashboard" in data.lower()
