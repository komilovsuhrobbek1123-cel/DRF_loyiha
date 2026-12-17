from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models
from django.db.models import Q

from config.storage import private_storage
from config.validators import validate_file_size


class Specialty(models.Model):
    name = models.CharField("Nomi", max_length=100, unique=True)

    class Meta:
        verbose_name = "Mutaxassislik"
        verbose_name_plural = "Mutaxassisliklar"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Doctor(models.Model):
    # Shifokor tizimga kirishi uchun hisob. Admin bog'lab qo'yadi
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="doctor",
        verbose_name="Foydalanuvchi",
    )
    full_name = models.CharField("F.I.Sh.", max_length=150)
    specialty = models.ForeignKey(
        Specialty, on_delete=models.PROTECT, related_name="doctors", verbose_name="Mutaxassislik"
    )
    room = models.CharField("Xona", max_length=20)
    experience = models.PositiveSmallIntegerField("Tajriba (yil)", default=0)
    price = models.PositiveIntegerField("Qabul narxi (so'm)")
    photo = models.ImageField(
        "Rasm", upload_to="doctors/", blank=True, validators=[validate_file_size]
    )
    is_active = models.BooleanField("Ishlaydi", default=True)

    class Meta:
        verbose_name = "Shifokor"
        verbose_name_plural = "Shifokorlar"
        ordering = ["full_name", "id"]

    def __str__(self):
        return self.full_name


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Kutilmoqda"
        CONFIRMED = "confirmed", "Tasdiqlandi"
        DONE = "done", "Yakunlandi"
        CANCELLED = "cancelled", "Bekor qilindi"

    doctor = models.ForeignKey(
        Doctor, on_delete=models.CASCADE, related_name="appointments", verbose_name="Shifokor"
    )
    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="appointments",
        verbose_name="Bemor",
    )
    date = models.DateField("Sana")
    time = models.TimeField("Vaqt")
    complaint = models.TextField("Shikoyat", blank=True)
    file = models.FileField(
        "Tahlil fayli",
        upload_to="analyses/",
        storage=private_storage,
        blank=True,
        validators=[FileExtensionValidator(["pdf", "jpg", "jpeg", "png", "txt"]), validate_file_size],
    )
    status = models.CharField(
        "Holati", max_length=20, choices=Status.choices, default=Status.PENDING
    )
    created_at = models.DateTimeField("Yaratilgan", auto_now_add=True)

    class Meta:
        verbose_name = "Qabul"
        verbose_name_plural = "Qabullar"
        ordering = ["date", "time", "id"]
        constraints = [
            # Bekor qilinmagan qabullar orasida vaqt takrorlanmaydi
            models.UniqueConstraint(
                fields=["doctor", "date", "time"],
                condition=Q(status__in=["pending", "confirmed", "done"]),
                name="doctor_slot_is_free",
            )
        ]

    def __str__(self):
        return f"{self.doctor}: {self.date} {self.time:%H:%M}"
