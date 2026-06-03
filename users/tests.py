from django.test import TestCase
from django.urls import reverse

from .models import Skill, User


class UserModelTests(TestCase):
    def test_create_user_with_email(self):
        user = User.objects.create_user(
            email="test@example.com",
            password="password",
            name="Test",
            surname="User",
            phone="+79000000010",
        )

        self.assertEqual(user.email, "test@example.com")
        self.assertTrue(user.check_password("password"))
        self.assertTrue(user.avatar)


class UsersViewsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="user@example.com",
            password="password",
            name="Иван",
            surname="Иванов",
            phone="+79000000011",
        )
        self.skill = Skill.objects.create(name="Python")
        self.user.skills.add(self.skill)

    def test_users_list_available(self):
        response = self.client.get(reverse("users:list"))

        self.assertEqual(response.status_code, 200)

    def test_users_list_filter_by_skill(self):
        response = self.client.get(
            reverse("users:list"),
            {
                "skill": "Python",
            },
        )

        self.assertEqual(response.status_code, 200)

    def test_skill_suggest(self):
        response = self.client.get(
            reverse("users:skills_suggest"),
            {
                "q": "Py",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]["name"], "Python")
