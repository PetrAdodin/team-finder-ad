from django.core.management.base import BaseCommand

from projects.models import Project
from users.models import Skill, User


class Command(BaseCommand):
    help = "Создаёт тестовых пользователей, навыки и проекты."

    def handle(self, *args, **options):
        skills = {}

        for skill_name in [
            "Python",
            "Django",
            "JavaScript",
            "React",
            "PostgreSQL",
            "Docker",
            "HTML",
            "CSS",
        ]:
            skill, _ = Skill.objects.get_or_create(name=skill_name)
            skills[skill_name] = skill

        users_data = [
            {
                "email": "maria@yandex.ru",
                "password": "password",
                "name": "Мария",
                "surname": "Иванова",
                "phone": "+79000000001",
                "github_url": "https://github.com/maria",
                "about": "Backend-разработчик, люблю Django.",
                "skills": ["Python", "Django", "PostgreSQL"],
            },
            {
                "email": "petr@example.com",
                "password": "password",
                "name": "Пётр",
                "surname": "Петров",
                "phone": "+79000000002",
                "github_url": "https://github.com/petr",
                "about": "Frontend-разработчик.",
                "skills": ["JavaScript", "React", "HTML", "CSS"],
            },
            {
                "email": "anna@example.com",
                "password": "password",
                "name": "Анна",
                "surname": "Смирнова",
                "phone": "+79000000003",
                "github_url": "https://github.com/anna",
                "about": "Fullstack-разработчик.",
                "skills": ["Python", "Django", "Docker"],
            },
        ]

        users = []

        for item in users_data:
            user, created = User.objects.get_or_create(
                email=item["email"],
                defaults={
                    "name": item["name"],
                    "surname": item["surname"],
                    "phone": item["phone"],
                    "github_url": item["github_url"],
                    "about": item["about"],
                },
            )

            if created:
                user.set_password(item["password"])
                user.save()

            user.skills.set([skills[name] for name in item["skills"]])
            users.append(user)

        projects_data = [
            {
                "name": "PetHub",
                "description": "Платформа для публикации pet-проектов.",
                "owner": users[0],
                "github_url": "https://github.com/maria/pethub",
            },
            {
                "name": "Design Board",
                "description": "Доска для совместной работы дизайнеров.",
                "owner": users[1],
                "github_url": "https://github.com/petr/design-board",
            },
            {
                "name": "Deploy Helper",
                "description": "Сервис для подготовки Django-проектов к деплою.",
                "owner": users[2],
                "github_url": "https://github.com/anna/deploy-helper",
            },
        ]

        for item in projects_data:
            project, _ = Project.objects.get_or_create(
                name=item["name"],
                owner=item["owner"],
                defaults={
                    "description": item["description"],
                    "github_url": item["github_url"],
                    "status": Project.STATUS_OPEN,
                },
            )
            project.participants.add(item["owner"])

        self.stdout.write(self.style.SUCCESS("Тестовые данные созданы."))
