from django.core.management.base import BaseCommand
from users.models import User, Skill
from projects.models import Project


class Command(BaseCommand):
    help = "Создаёт тестовых пользователей и по одному проекту на каждого"

    def handle(self, *args, **options):
        skills_data = ["Python", "Django", "React", "PostgreSQL", "Docker"]
        skills = {}
        for name in skills_data:
            skill, _ = Skill.objects.get_or_create(name=name)
            skills[name] = skill

        users_data = [
            {
                "email": "alex@example.com",
                "name": "Алексей",
                "surname": "Иванов",
                "phone": "+79991112233",
                "about": "Backend-разработчик, люблю Python.",
                "github_url": "https://github.com/alex",
            },
            {
                "email": "maria@example.com",
                "name": "Мария",
                "surname": "Петрова",
                "phone": "+79992223344",
                "about": "Frontend-разработчица, React и TypeScript.",
                "github_url": "https://github.com/maria",
            },
            {
                "email": "dmitry@example.com",
                "name": "Дмитрий",
                "surname": "Сидоров",
                "phone": "+79993334455",
                "about": "DevOps, Docker и Kubernetes.",
                "github_url": "https://github.com/dmitry",
            },
            {
                "email": "elena@example.com",
                "name": "Елена",
                "surname": "Козлова",
                "phone": "+79994445566",
                "about": "Data Scientist, Python и SQL.",
                "github_url": "https://github.com/elena",
            },
        ]

        for user_data in users_data:
            user, created = User.objects.get_or_create(
                email=user_data["email"],
                defaults={
                    "name": user_data["name"],
                    "surname": user_data["surname"],
                    "phone": user_data["phone"],
                    "about": user_data["about"],
                    "github_url": user_data["github_url"],
                },
            )
            if created:
                user.set_password("testpass123")
                user.save()
                self.stdout.write(f"Создан пользователь {user.email}")

            if user_data["name"] == "Алексей":
                user.skills.add(skills["Python"], skills["Django"])
            elif user_data["name"] == "Мария":
                user.skills.add(skills["React"], skills["Python"])
            elif user_data["name"] == "Дмитрий":
                user.skills.add(skills["Docker"], skills["PostgreSQL"])
            elif user_data["name"] == "Елена":
                user.skills.add(skills["Python"], skills["PostgreSQL"])

            if not Project.objects.filter(owner=user).exists():
                project = Project.objects.create(
                     name=f"Проект от {user.name}",
                     description=...,
                     owner=user,
                     status="open",
                     github_url=user.github_url,
                     )
                project.participants.add(user)
                self.stdout.write(f"  + проект для {user.email}")

        self.stdout.write(self.style.SUCCESS("Тестовые данные загружены!"))
