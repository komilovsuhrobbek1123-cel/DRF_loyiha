from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "role", "is_staff", "is_active")
    list_filter = ("role", "is_staff", "is_active")
    fieldsets = UserAdmin.fieldsets + (("Qo'shimcha", {"fields": ("phone", "role")}),)
    add_fieldsets = (
        (None, {"fields": ("username", "email", "role", "password1", "password2")}),
    )
