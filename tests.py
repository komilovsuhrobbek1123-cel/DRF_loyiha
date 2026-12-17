from datetime import timedelta

from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from rest_framework.test import APITestCase

from users.models import User

from .models import Appointment, Doctor, Specialty


def next_weekday(weekday):
    """Kelasi haftadagi kerakli kun (0 - dushanba, 6 - yakshanba)."""
    today = timezone.localdate()
    return today + timedelta(days=7 - today.weekday() + weekday)


class ClinicTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.patient = User.objects.create_user("ali", "ali@test.uz", "x")
        self.patient2 = User.objects.create_user("vali", "vali@test.uz", "x")
        self.doctor_user = User.objects.create_user("lola", "lola@test.uz", "x", role="doctor")
        self.admin = User.objects.create_user("boss", "boss@test.uz", "x", is_staff=True)
        self.specialty = Specialty.objects.create(name="Kardiolog")
        self.doctor = self.make_doctor("Karimova Lola", 150000, 12, user=self.doctor_user)
        self.doctor2 = self.make_doctor("Aliyev Nodir", 90000, 3)
        self.monday = next_weekday(0)

    def make_doctor(self, name, price, experience, user=None):
        return Doctor.objects.create(
            full_name=name, specialty=self.specialty, room="5", price=price,
            experience=experience, user=user,
        )

    def book(self, time="10:00", date=None, doctor=None, **extra):
        data = {"doctor": (doctor or self.doctor).pk, "date": date or self.monday, "time": time}
        return self.client.post("/api/appointments/", {**data, **extra}, format="multipart")

    def test_doctors_filter_search_ordering(self):
        url = "/api/doctors/"
        self.assertEqual(self.client.get(url).data["count"], 2)
        self.assertEqual(self.client.get(url, {"price_max": 100000}).data["count"], 1)
        self.assertEqual(self.client.get(url, {"experience_min": 10}).data["count"], 1)
        self.assertEqual(self.client.get(url, {"search": "karimova"}).data["count"], 1)
        results = self.client.get(url, {"ordering": "price"}).data["results"]
        self.assertEqual(results[0]["full_name"], "Aliyev Nodir")

    def test_only_admin_adds_doctor(self):
        data = {"full_name": "Yangi", "specialty": self.specialty.pk, "room": "1", "price": 1000}
        self.client.force_authenticate(self.patient)
        self.assertEqual(self.client.post("/api/doctors/", data).status_code, 403)
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.post("/api/doctors/", data).status_code, 201)

    def test_free_slots(self):
        url = f"/api/doctors/{self.doctor.pk}/free-slots/"
        self.assertEqual(self.client.get(url).status_code, 400)
        self.assertEqual(self.client.get(url, {"date": "2027-99-99"}).status_code, 400)
        slots = self.client.get(url, {"date": self.monday}).data["slots"]
        self.assertEqual((len(slots), slots[0]), (14, "09:00"))
        self.assertNotIn("13:30", slots)
        self.client.force_authenticate(self.patient)
        self.book("09:00")
        slots = self.client.get(url, {"date": self.monday}).data["slots"]
        self.assertNotIn("09:00", slots)
        self.assertEqual(self.client.get(url, {"date": next_weekday(6)}).data["slots"], [])

    def test_booking_rules(self):
        self.assertEqual(self.book().status_code, 401)
        self.client.force_authenticate(self.patient)
        response = self.book("10:00")
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual((response.data["time"], response.data["status"]), ("10:00", "pending"))
        # Bemor shu vaqtda boshqa shifokorga yozila olmaydi
        self.assertEqual(self.book("10:00", doctor=self.doctor2).status_code, 400)
        # Boshqa bemor band vaqtga yozila olmaydi
        self.client.force_authenticate(self.patient2)
        self.assertEqual(self.book("10:00").status_code, 400)
        self.assertEqual(self.book("10:15").status_code, 400)
        self.assertEqual(self.book("13:00").status_code, 400)
        self.assertEqual(self.book("20:00").status_code, 400)
        yesterday = timezone.localdate() - timedelta(days=1)
        self.assertEqual(self.book("10:00", date=yesterday).status_code, 400)

    def test_cancelled_slot_is_free_again(self):
        self.client.force_authenticate(self.patient)
        url = f"/api/appointments/{self.book().data['id']}/cancel/"
        self.assertEqual(self.client.post(url).data["status"], "cancelled")
        self.assertEqual(self.client.post(url).status_code, 400)
        self.client.force_authenticate(self.patient2)
        self.assertEqual(self.book().status_code, 201)

    def test_only_doctor_confirms_and_finishes(self):
        self.client.force_authenticate(self.patient)
        url = f"/api/appointments/{self.book().data['id']}/"
        self.assertEqual(self.client.post(f"{url}confirm/").status_code, 403)
        self.client.force_authenticate(self.doctor_user)
        self.assertEqual(self.client.post(f"{url}finish/").status_code, 400)
        self.assertEqual(self.client.post(f"{url}confirm/").data["status"], "confirmed")
        self.assertEqual(self.client.post(f"{url}finish/").data["status"], "done")

    def test_appointments_are_private(self):
        self.client.force_authenticate(self.patient)
        appointment_id = self.book().data["id"]
        self.client.force_authenticate(self.patient2)
        self.assertEqual(self.client.get("/api/appointments/").data["count"], 0)
        self.assertEqual(self.client.get(f"/api/appointments/{appointment_id}/").status_code, 404)
        self.client.force_authenticate(self.doctor_user)
        self.assertEqual(self.client.get("/api/appointments/").data["count"], 1)

    def test_file_upload_and_download(self):
        self.client.force_authenticate(self.patient)
        response = self.book(file=SimpleUploadedFile("tahlil.txt", b"Gemoglobin 130"))
        self.assertTrue(response.data["has_file"], response.data)
        url = f"/api/appointments/{response.data['id']}/file/"
        self.assertEqual(b"".join(self.client.get(url).streaming_content), b"Gemoglobin 130")
        self.client.force_authenticate(self.patient2)
        self.assertEqual(self.client.get(url).status_code, 404)
        bad = self.book("11:00", file=SimpleUploadedFile("virus.exe", b"MZ"))
        self.assertEqual(bad.status_code, 400)

    def test_pagination(self):
        for number in range(11):
            self.make_doctor(f"Shifokor {number}", 50000, 1)
        data = self.client.get("/api/doctors/", {"page": 2}).data
        self.assertEqual((data["count"], len(data["results"])), (13, 3))

    def test_deleted_doctor_keeps_history(self):
        self.client.force_authenticate(self.patient)
        self.book()
        self.client.force_authenticate(self.admin)
        self.assertEqual(self.client.delete(f"/api/doctors/{self.doctor.pk}/").status_code, 204)
        self.assertEqual(Appointment.objects.count(), 1)
        self.assertEqual(self.client.get("/api/doctors/").data["count"], 1)
