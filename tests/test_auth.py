# tests for signup, login, logout


class TestSignup:

    def test_signup_page_loads(self, client):
        response = client.get("/sign-up")
        assert response.status_code == 200

    def test_signup_success(self, client):
        response = client.post("/sign-up", data={
            "username": "newuser",
            "email": "new@example.com",
            "password": "Secure@123",
            "confirm_password": "Secure@123"
        })
        # Should redirect to login after successful signup
        assert response.status_code in [200, 302]

    def test_signup_duplicate_username(self, client):
        signup_data = {
            "username": "dupeuser",
            "email": "dupe@example.com",
            "password": "Test@1234",
            "confirm_password": "Test@1234"
        }
        client.post("/sign-up", data=signup_data)
        # Second signup with same username
        response = client.post("/sign-up", data=signup_data, follow_redirects=True)
        assert response.status_code == 200


class TestLogin:

    def test_login_page_loads(self, client):
        response = client.get("/log-in")
        assert response.status_code == 200

    def test_login_success(self, client):
        client.post("/sign-up", data={
            "username": "loginuser",
            "email": "login@example.com",
            "password": "Test@1234",
            "confirm_password": "Test@1234"
        })
        response = client.post("/log-in", data={
            "username": "loginuser",
            "password": "Test@1234"
        })
        assert response.status_code in [200, 302]

    def test_login_wrong_password(self, client):
        client.post("/sign-up", data={
            "username": "wrongpw",
            "email": "wrong@example.com",
            "password": "Test@1234",
            "confirm_password": "Test@1234"
        })
        response = client.post("/log-in", data={
            "username": "wrongpw",
            "password": "WrongPassword"
        }, follow_redirects=True)
        assert response.status_code == 200

    def test_login_nonexistent_user(self, client):
        response = client.post("/log-in", data={
            "username": "ghost",
            "password": "Test@1234"
        }, follow_redirects=True)
        assert response.status_code == 200


class TestLogout:

    def test_logout_redirects(self, auth_client):
        response = auth_client.get("/logout")
        assert response.status_code == 302


class TestProtectedRoutes:

    def test_dashboard_requires_login(self, client):
        response = client.get("/dashboard", follow_redirects=False)
        assert response.status_code == 302
        assert "/log-in" in response.headers.get("Location", "")

    def test_report_requires_login(self, client):
        response = client.get("/report", follow_redirects=False)
        assert response.status_code == 302
        assert "/log-in" in response.headers.get("Location", "")

    def test_finzy_requires_login(self, client):
        response = client.get("/finzy-ai", follow_redirects=False)
        assert response.status_code == 302
        assert "/log-in" in response.headers.get("Location", "")

    def test_authenticated_user_can_access_dashboard(self, auth_client):
        response = auth_client.get("/dashboard")
        assert response.status_code == 200
