from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin

from .managers import CustomUserManager
from .utils import generate_avatar

MAX_LENGTH_NAME = 124
MAX_LENGTH_SURNAME = 124
MAX_LENGTH_PHONE = 12
MAX_LENGTH_ABOUT = 256


class Skill(models.Model):
    name = models.CharField(max_length=124, verbose_name="Название")

    class Meta:
        verbose_name = "Навык"
        verbose_name_plural = "Навыки"

    def __str__(self):
        return self.name


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True, verbose_name="Email")
    name = models.CharField(max_length=MAX_LENGTH_NAME, verbose_name="Имя")
    surname = models.CharField(max_length=MAX_LENGTH_SURNAME,
                               verbose_name="Фамилия")
    phone = models.CharField(
        max_length=MAX_LENGTH_PHONE,
        blank=True,
        null=True,
        verbose_name="Телефон",
    )
    github_url = models.URLField(blank=True, null=True,
                                 verbose_name="Ссылка на GitHub")
    about = models.TextField(
        max_length=MAX_LENGTH_ABOUT,
        blank=True,
        null=True,
        verbose_name="О себе",
    )
    avatar = models.ImageField(upload_to="avatars/", blank=True,
                               verbose_name="Аватар")

    is_active = models.BooleanField(default=True, verbose_name="Активен")
    is_staff = models.BooleanField(default=False, verbose_name="Администратор")

    skills = models.ManyToManyField(
        Skill,
        blank=True,
        related_name='users',
        verbose_name="Навыки",
    )

    objects = CustomUserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name", "surname"]

    def __str__(self):
        return f"{self.name} {self.surname} ({self.email})"

    def save(self, *args, **kwargs):
        if not self.avatar and self.name:
            generate_avatar(self)
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
