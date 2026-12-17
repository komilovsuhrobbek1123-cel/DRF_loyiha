from rest_framework.permissions import SAFE_METHODS, BasePermission


class IsAdminOrReadOnly(BasePermission):
    """O'qish hammaga, o'zgartirish faqat adminga."""

    def has_permission(self, request, view):
        return request.method in SAFE_METHODS or bool(request.user and request.user.is_staff)


class IsAppointmentDoctor(BasePermission):
    """Faqat qabul yozilgan shifokor (yoki admin)."""

    message = "Bu amal faqat qabul shifokori uchun."

    def has_permission(self, request, view):
        return request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        return request.user.is_staff or obj.doctor.user_id == request.user.id
