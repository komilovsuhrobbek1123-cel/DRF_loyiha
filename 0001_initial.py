import django.core.validators
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models

import config.storage
import config.validators


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Specialty",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=100, unique=True, verbose_name="Nomi")),
            ],
            options={"verbose_name": "Mutaxassislik", "verbose_name_plural": "Mutaxassisliklar", "ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="Doctor",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("full_name", models.CharField(max_length=150, verbose_name="F.I.Sh.")),
                ("room", models.CharField(max_length=20, verbose_name="Xona")),
                ("experience", models.PositiveSmallIntegerField(default=0, verbose_name="Tajriba (yil)")),
                ("price", models.PositiveIntegerField(verbose_name="Qabul narxi (so'm)")),
                ("photo", models.ImageField(blank=True, upload_to="doctors/", validators=[config.validators.validate_file_size], verbose_name="Rasm")),
                ("is_active", models.BooleanField(default=True, verbose_name="Ishlaydi")),
                ("specialty", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="doctors", to="clinic.specialty", verbose_name="Mutaxassislik")),
                ("user", models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="doctor", to=settings.AUTH_USER_MODEL, verbose_name="Foydalanuvchi")),
            ],
            options={"verbose_name": "Shifokor", "verbose_name_plural": "Shifokorlar", "ordering": ["full_name", "id"]},
        ),
        migrations.CreateModel(
            name="Appointment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("date", models.DateField(verbose_name="Sana")),
                ("time", models.TimeField(verbose_name="Vaqt")),
                ("complaint", models.TextField(blank=True, verbose_name="Shikoyat")),
                ("file", models.FileField(blank=True, storage=config.storage.private_storage, upload_to="analyses/", validators=[django.core.validators.FileExtensionValidator(["pdf", "jpg", "jpeg", "png", "txt"]), config.validators.validate_file_size], verbose_name="Tahlil fayli")),
                ("status", models.CharField(choices=[("pending", "Kutilmoqda"), ("confirmed", "Tasdiqlandi"), ("done", "Yakunlandi"), ("cancelled", "Bekor qilindi")], default="pending", max_length=20, verbose_name="Holati")),
                ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan")),
                ("doctor", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="appointments", to="clinic.doctor", verbose_name="Shifokor")),
                ("patient", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="appointments", to=settings.AUTH_USER_MODEL, verbose_name="Bemor")),
            ],
            options={
                "verbose_name": "Qabul",
                "verbose_name_plural": "Qabullar",
                "ordering": ["date", "time", "id"],
                "constraints": [
                    models.UniqueConstraint(condition=models.Q(("status__in", ["pending", "confirmed", "done"])), fields=("doctor", "date", "time"), name="doctor_slot_is_free")
                ],
            },
        ),
    ]
