from http import HTTPStatus

from django.test import TestCase
from django.urls import reverse

from .models import Skill, User

USERS_LIST_URL_NAME = "users:list"
SKILLS_SUGGEST_URL_NAME = "users:skills_suggest"

TEST_USER_EMAIL = "test@example.com"
TEST_USER_PASSWORD = "password"
TEST_USER_NAME = "Test"
TEST_USER_SURNAME = "User"
TEST_USER_PHONE = "+79000000010"

USER_EMAIL = "user@example.com"
USER_PASSWORD = "password"
USER_NAME = "Иван"
USER_SURNAME = "Иванов"
USER_PHONE = "+79000000011"

SKILL_PYTHON = "Python"
SKILL_QUERY = "Py"


class UserModelTests(TestCase):
    def test_create_user_with_email(self):
        user = User.objects.create_user(
            email=TEST_USER_EMAIL,
            password=TEST_USER_PASSWORD,
            name=TEST_USER_NAME,
            surname=TEST_USER_SURNAME,
            phone=TEST_USER_PHONE,
        )

        self.assertEqual(user.email, TEST_USER_EMAIL)
        self.assertTrue(user.check_password(TEST_USER_PASSWORD))
        self.assertTrue(user.avatar)


class UsersViewsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email=USER_EMAIL,
            password=USER_PASSWORD,
            name=USER_NAME,
            surname=USER_SURNAME,
            phone=USER_PHONE,
        )
        self.skill = Skill.objects.create(name=SKILL_PYTHON)
        self.user.skills.add(self.skill)

    def test_users_list_available(self):
        response = self.client.get(reverse(USERS_LIST_URL_NAME))

        self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_users_list_filter_by_skill(self):
        response = self.client.get(
            reverse(USERS_LIST_URL_NAME),
            {
                "skill": SKILL_PYTHON,
            },
        )

        self.assertEqual(response.status_code, HTTPStatus.OK)

    def test_skill_suggest(self):
        response = self.client.get(
            reverse(SKILLS_SUGGEST_URL_NAME),
            {
                "q": SKILL_QUERY,
            },
        )

        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertEqual(response.json()[0]["name"], SKILL_PYTHON)
