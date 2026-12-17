from io import StringIO
from unittest import mock

from django.core.cache import cache
from django.core.management import call_command
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework.throttling import ScopedRateThrottle

from config.demo import DEMO_PASSWORD

from .models import User

PASSWORD = "Murakkab#2026"


class AuthTests(APITestCase):
    def setUp(self):
        cache.clear()  # throttling hisoblagichi testlar orasida tozalanadi
        self.user = User.objects.create_user("ali", "ali@test.uz", PASSWORD)

    def login(self):
        return self.client.post(
            reverse("jwt-login"), {"username": "ali", "password": PASSWORD}
        ).data

    def test_register(self):
        data = {"username": "vali", "email": "vali@test.uz", "password": PASSWORD}
        response = self.client.post(reverse("register"), data)
        self.assertEqual(response.status_code, 201, response.data)
        self.assertNotIn("password", response.data)
        self.assertTrue(User.objects.get(username="vali").check_password(PASSWORD))

    def test_register_rejects_weak_password_and_unknown_role(self):
        data = {"username": "vali", "email": "vali@test.uz", "password": "12345"}
        self.assertEqual(self.client.post(reverse("register"), data).status_code, 400)
        data.update(password=PASSWORD, role="admin")
        self.assertEqual(self.client.post(reverse("register"), data).status_code, 400)

    def test_register_cannot_create_staff(self):
        data = {"username": "xaker", "email": "x@test.uz", "password": PASSWORD, "is_staff": True}
        self.client.post(reverse("register"), data)
        self.assertFalse(User.objects.get(username="xaker").is_staff)

    def test_jwt_login_and_profile(self):
        tokens = self.login()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        response = self.client.get(reverse("me"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["username"], "ali")

    def test_token_login(self):
        token = self.client.post(
            reverse("token-login"), {"username": "ali", "password": PASSWORD}
        ).data["token"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
        self.assertEqual(self.client.get(reverse("me")).status_code, 200)

    def test_session_login(self):
        self.client.login(username="ali", password=PASSWORD)
        self.assertEqual(self.client.get(reverse("me")).status_code, 200)

    def test_profile_requires_login(self):
        self.assertEqual(self.client.get(reverse("me")).status_code, 401)

    def test_user_cannot_change_own_role(self):
        self.client.force_authenticate(self.user)
        old_role = self.user.role
        self.client.patch(reverse("me"), {"role": "admin", "phone": "+998901234567"})
        self.user.refresh_from_db()
        self.assertEqual(self.user.role, old_role)
        self.assertEqual(self.user.phone, "+998901234567")

    def test_logout_blacklists_refresh_token(self):
        tokens = self.login()
        data = {"refresh": tokens["refresh"]}
        self.assertEqual(self.client.post(reverse("jwt-logout"), data).status_code, 200)
        self.assertEqual(self.client.post(reverse("jwt-refresh"), data).status_code, 401)

    def test_change_password(self):
        self.client.force_authenticate(self.user)
        url = reverse("change-password")
        wrong = {"old_password": "xato", "new_password": "Yangi#Parol77"}
        self.assertEqual(self.client.post(url, wrong).status_code, 400)
        right = {"old_password": PASSWORD, "new_password": "Yangi#Parol77"}
        self.assertEqual(self.client.post(url, right).status_code, 204)

    def test_login_throttling(self):
        with mock.patch.dict(ScopedRateThrottle.THROTTLE_RATES, {"auth": "3/min"}):
            codes = [
                self.client.post(reverse("jwt-login"), {"username": "a", "password": "b"}).status_code
                for _ in range(4)
            ]
        self.assertEqual(codes, [401, 401, 401, 429])


class SeedTests(APITestCase):
    def test_seed_is_repeatable_and_users_can_login(self):
        cache.clear()
        call_command("seed", stdout=StringIO())
        count = User.objects.count()
        call_command("seed", stdout=StringIO())
        self.assertEqual(User.objects.count(), count)
        for user in User.objects.all():
            data = {"username": user.username, "password": DEMO_PASSWORD}
            self.assertEqual(self.client.post(reverse("jwt-login"), data).status_code, 200)


class PageTests(APITestCase):
    def test_pages_open(self):
        for name in ["home", "csr", "healthz", "schema", "swagger", "redoc"]:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)
