from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Django foydalanuvchisiga telefon va rol qo'shilgan."""

    class Role(models.TextChoices):
        PATIENT = "patient", "Bemor"
        DOCTOR = "doctor", "Shifokor"

    # Ro'yxatdan o'tishda faqat shu rollarni tanlash mumkin
    OPEN_ROLES = (Role.PATIENT,)

    email = models.EmailField("Email", unique=True)
    phone = models.CharField("Telefon", max_length=20, blank=True)
    role = models.CharField(
        "Rol", max_length=20, choices=Role.choices, default=Role.PATIENT
    )

    class Meta:
        verbose_name = "Foydalanuvchi"
        verbose_name_plural = "Foydalanuvchilar"
        ordering = ["id"]

    def __str__(self):
        return self.username
