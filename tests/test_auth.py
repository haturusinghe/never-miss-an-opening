from django.contrib.auth import get_user_model
from django.test import Client, TestCase


class AuthenticationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.credentials = {"username": "student", "password": "test-only-password"}
        get_user_model().objects.create_user(**cls.credentials)

    def test_dashboard_requires_login(self):
        self.assertRedirects(self.client.get("/"), "/dashboard/", fetch_redirect_response=False)
        self.assertRedirects(self.client.get("/dashboard/"), "/login/?next=/dashboard/")

    def test_invalid_password(self):
        response = self.client.post("/login/", {"username": "student", "password": "wrong"})
        self.assertContains(response, "Sign-in failed")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_dashboard_and_logout(self):
        client = Client(enforce_csrf_checks=True)
        client.get("/login/")
        data = dict(self.credentials, csrfmiddlewaretoken=client.cookies["csrftoken"].value)
        self.assertRedirects(client.post("/login/", data), "/dashboard/")
        page = client.get("/dashboard/")
        self.assertContains(page, "Welcome, student")
        self.assertEqual(client.get("/logout/").status_code, 405)
        self.assertEqual(client.post("/logout/").status_code, 403)
        token = client.cookies["csrftoken"].value
        self.assertRedirects(client.post("/logout/", {"csrfmiddlewaretoken": token}), "/login/")
        self.assertRedirects(client.get("/dashboard/"), "/login/?next=/dashboard/")
