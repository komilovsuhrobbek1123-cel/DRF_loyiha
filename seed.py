from django.core.management.base import BaseCommand

from clinic.models import Doctor, Specialty
from config.demo import demo_user

DOCTORS = [
    ("Karimova Lola Rustamovna", "Kardiolog", "12", 14, 150000),
    ("Aliyev Nodir Botirovich", "Terapevt", "3", 8, 90000),
    ("Saidova Malika Akmalovna", "Pediatr", "7", 11, 110000),
    ("Tursunov Jasur Olimovich", "Stomatolog", "21", 6, 130000),
    ("Yo'ldosheva Nilufar Anvarovna", "Nevrolog", "15", 17, 160000),
    ("Rahimov Sardor Ilhomovich", "Oftalmolog", "9", 5, 100000),
]


class Command(BaseCommand):
    help = "Namunaviy shifokorlar va foydalanuvchilarni yaratadi"

    def handle(self, *args, **options):
        doctor_user = demo_user("shifokor", "doctor")
        demo_user("bemor", "patient")
        for index, (name, specialty, room, experience, price) in enumerate(DOCTORS):
            Doctor.objects.get_or_create(
                full_name=name,
                defaults={
                    "user": doctor_user if index == 0 else None,
                    "specialty": Specialty.objects.get_or_create(name=specialty)[0],
                    "room": room,
                    "experience": experience,
                    "price": price,
                },
            )
        self.stdout.write(self.style.SUCCESS("Namunaviy ma'lumotlar tayyor."))
