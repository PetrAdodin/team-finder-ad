from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.db import models

from .utils import generate_default_avatar

USER_FIELD_MAX_LENGTH = 124
USER_PHONE_MAX_LENGTH = 12
USER_ABOUT_MAX_LENGTH = 256


class Skill(models.Model):
    name = models.CharField(
        "Название навыка",
        max_length=USER_FIELD_MAX_LENGTH,
        unique=True,
        db_index=True,
    )

    class Meta:
        ordering = ("name",)
        verbose_name = "Навык"
        verbose_name_plural = "Навыки"

    def __str__(self):
        return self.name


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email обязателен.")

        email = self.normalize_email(email)
        user = self.model(
            email=email,
            **extra_fields,
        )

        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()

        user.save(using=self._db)

        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("name", "Admin")
        extra_fields.setdefault("surname", "User")
        extra_fields.setdefault("phone", "+70000000000")
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Суперпользователь должен иметь is_staff=True.")

        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Суперпользователь должен иметь is_superuser=True.")

        return self.create_user(
            email=email,
            password=password,
            **extra_fields,
        )


def user_avatar_upload_to(instance, filename):
    return f"users/{instance.pk or 'new'}/avatar/{filename}"


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(
        "Адрес электронной почты",
        unique=True,
    )
    name = models.CharField(
        "Имя",
        max_length=USER_FIELD_MAX_LENGTH,
    )
    surname = models.CharField(
        "Фамилия",
        max_length=USER_FIELD_MAX_LENGTH,
    )
    avatar = models.ImageField(
        "Аватар",
        upload_to=user_avatar_upload_to,
        blank=True,
    )
    phone = models.CharField(
        "Телефон",
        max_length=USER_PHONE_MAX_LENGTH,
        unique=True,
        null=True,
        blank=True,
    )
    github_url = models.URLField(
        "GitHub",
        blank=True,
    )
    about = models.TextField(
        "О себе",
        max_length=USER_ABOUT_MAX_LENGTH,
        blank=True,
    )
    skills = models.ManyToManyField(
        Skill,
        blank=True,
        related_name="users",
        verbose_name="Навыки",
    )
    is_active = models.BooleanField(
        "Активный пользователь",
        default=True,
    )
    is_staff = models.BooleanField(
        "Администратор",
        default=False,
    )

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = [
        "name",
        "surname",
    ]

    class Meta:
        ordering = ("id",)
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        indexes = [
            models.Index(fields=["email"]),
            models.Index(fields=["surname", "name"]),
        ]

    def __str__(self):
        return f"{self.surname} {self.name}"

    def save(self, *args, **kwargs):
        if not self.avatar:
            self.avatar.save(
                f"default_avatar_{self.email}.png",
                generate_default_avatar(self),
                save=False,
            )

        super().save(*args, **kwargs)
