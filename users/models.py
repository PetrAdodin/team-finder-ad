from io import BytesIO
import random

from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.core.files.base import ContentFile
from django.db import models
from PIL import Image, ImageDraw, ImageFont


class Skill(models.Model):
    name = models.CharField(
        "Название навыка",
        max_length=124,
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
        max_length=124,
    )
    surname = models.CharField(
        "Фамилия",
        max_length=124,
    )
    avatar = models.ImageField(
        "Аватар",
        upload_to=user_avatar_upload_to,
        blank=True,
    )
    phone = models.CharField(
        "Телефон",
        max_length=12,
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
        max_length=256,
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
                self._generate_default_avatar(),
                save=False,
            )

        super().save(*args, **kwargs)

    def _generate_default_avatar(self):
        colors = [
            "#D7E8FA",
            "#E4F3D8",
            "#F8E6D2",
            "#EADCF8",
            "#D9F0EF",
        ]

        image = Image.new(
            "RGB",
            (256, 256),
            color=random.choice(colors),
        )

        draw = ImageDraw.Draw(image)
        letter = (self.name[:1] or self.email[:1] or "?").upper()

        try:
            font = ImageFont.truetype("arial.ttf", 120)
        except OSError:
            font = ImageFont.load_default()

        bbox = draw.textbbox((0, 0), letter, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        position = (
            (256 - text_width) / 2,
            (256 - text_height) / 2 - 10,
        )

        draw.text(
            position,
            letter,
            fill="#2F3A4A",
            font=font,
        )

        buffer = BytesIO()
        image.save(buffer, format="PNG")

        return ContentFile(buffer.getvalue())
