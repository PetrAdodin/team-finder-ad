from django.test import TestCase
from django.urls import reverse

from users.models import User
from .models import Project


class ProjectViewsTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(
            email="owner@example.com",
            password="password",
            name="Owner",
            surname="User",
            phone="+79000000021",
        )
        self.member = User.objects.create_user(
            email="member@example.com",
            password="password",
            name="Member",
            surname="User",
            phone="+79000000022",
        )
        self.project = Project.objects.create(
            name="Test project",
            description="Description",
            owner=self.owner,
            github_url="https://github.com/example/project",
        )
        self.project.participants.add(self.owner)

    def test_project_list_available(self):
        response = self.client.get(reverse("projects:list"))

        self.assertEqual(response.status_code, 200)

    def test_project_detail_available(self):
        response = self.client.get(
            reverse(
                "projects:detail",
                kwargs={
                    "project_id": self.project.id,
                },
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_owner_can_complete_project(self):
        self.client.login(
            email="owner@example.com",
            password="password",
        )

        response = self.client.post(
            reverse(
                "projects:complete",
                kwargs={
                    "project_id": self.project.id,
                },
            )
        )

        self.assertEqual(response.status_code, 200)
        self.project.refresh_from_db()
        self.assertEqual(self.project.status, Project.STATUS_CLOSED)

    def test_user_can_toggle_participation(self):
        self.client.login(
            email="member@example.com",
            password="password",
        )

        response = self.client.post(
            reverse(
                "projects:toggle_participate",
                kwargs={
                    "project_id": self.project.id,
                },
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            self.project.participants.filter(pk=self.member.pk).exists()
        )