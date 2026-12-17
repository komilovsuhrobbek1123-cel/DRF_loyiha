from django.contrib import admin

from .models import Appointment, Doctor, Specialty

admin.site.register(Specialty)


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("full_name", "specialty", "room", "experience", "price", "is_active")
    list_filter = ("specialty", "is_active")
    search_fields = ("full_name",)


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("doctor", "patient", "date", "time", "status")
    list_filter = ("status", "date")
