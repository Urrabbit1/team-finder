from django.conf import settings
from django.db import models


OPEN = "open"
CLOSED = "closed"
STATUS_CHOICES = (
    (OPEN, "Open"),
    (CLOSED, "Closed"),
)
STATUS_MAX_LENGTH = 6


class Project(models.Model):
    name = models.CharField(max_length=200, verbose_name="Название")
    description = models.TextField(blank=True, verbose_name="Описание")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="owned_projects",
        verbose_name="Владелец",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания",
    )
    github_url = models.URLField(blank=True, null=True, verbose_name="GitHub")
    status = models.CharField(
        max_length=STATUS_MAX_LENGTH,
        choices=STATUS_CHOICES,
        default=OPEN,
        verbose_name="Статус",
    )
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        blank=True,
        related_name="participated_projects",
        verbose_name="Участники",
    )
    skills = models.ManyToManyField(
        "users.Skill",
        blank=True,
        related_name="projects",
        verbose_name="Навыки",
    )

    class Meta:
        verbose_name = "Проект"
        verbose_name_plural = "Проекты"
        ordering = ("-created_at",)

    def __str__(self):
        return self.name
