from django.db import IntegrityError, transaction
from django.db.models import Q
from django.utils.dateparse import parse_date
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from config.files import send_file

from .filters import AppointmentFilter, DoctorFilter
from .models import Appointment, Doctor, Specialty
from .permissions import IsAdminOrReadOnly, IsAppointmentDoctor
from .serializers import (
    AppointmentSerializer,
    DoctorSerializer,
    FreeSlotsSerializer,
    SpecialtySerializer,
)
from .slots import free_slots

Status = Appointment.Status


class SpecialtyViewSet(viewsets.ModelViewSet):
    queryset = Specialty.objects.all()
    serializer_class = SpecialtySerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ["name"]


class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.filter(is_active=True).select_related("specialty")
    serializer_class = DoctorSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_class = DoctorFilter
    search_fields = ["full_name", "specialty__name"]
    ordering_fields = ["full_name", "price", "experience"]

    def perform_destroy(self, instance):
        # Qabullar tarixi o'chib ketmasligi uchun shifokor faolsizlantiriladi
        instance.is_active = False
        instance.save(update_fields=["is_active"])

    @extend_schema(
        summary="Bo'sh vaqtlar",
        parameters=[OpenApiParameter("date", OpenApiTypes.DATE, required=True)],
        responses=FreeSlotsSerializer,
    )
    @action(detail=True, methods=["get"], url_path="free-slots", filterset_class=None)
    def free_slots(self, request, pk=None):
        try:
            date = parse_date(request.query_params.get("date", ""))
        except ValueError:
            date = None
        if date is None:
            raise ValidationError({"date": "Sanani YYYY-MM-DD ko'rinishida yuboring."})
        slots = free_slots(self.get_object(), date)
        return Response(FreeSlotsSerializer({"date": date, "slots": slots}).data)


class AppointmentViewSet(
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    viewsets.GenericViewSet,
):
    """Bemor o'z qabullarini, shifokor o'ziga yozilganlarni ko'radi."""

    queryset = Appointment.objects.select_related("doctor", "patient")
    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated]
    filterset_class = AppointmentFilter
    search_fields = ["doctor__full_name", "complaint"]
    ordering_fields = ["date", "created_at"]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if getattr(self, "swagger_fake_view", False) or user.is_staff:
            return queryset
        return queryset.filter(Q(patient=user) | Q(doctor__user=user))

    def perform_create(self, serializer):
        try:
            with transaction.atomic():
                serializer.save(patient=self.request.user)
        except IntegrityError:
            # Ikki bemor bir soniyada yozilsa, bazadagi cheklov ikkinchisini to'xtatadi
            raise ValidationError({"time": "Bu vaqtni hozirgina boshqa bemor band qildi."})

    def change_status(self, allowed, new_status):
        appointment = self.get_object()
        if appointment.status not in allowed:
            raise ValidationError(
                {"detail": f"Qabul holati: {appointment.get_status_display()}. Amal bajarilmadi."}
            )
        appointment.status = new_status
        appointment.save(update_fields=["status"])
        return Response(self.get_serializer(appointment).data)

    @extend_schema(summary="Tasdiqlash", request=None, responses=AppointmentSerializer)
    @action(detail=True, methods=["post"], permission_classes=[IsAppointmentDoctor])
    def confirm(self, request, pk=None):
        return self.change_status([Status.PENDING], Status.CONFIRMED)

    @extend_schema(summary="Yakunlash", request=None, responses=AppointmentSerializer)
    @action(detail=True, methods=["post"], permission_classes=[IsAppointmentDoctor])
    def finish(self, request, pk=None):
        return self.change_status([Status.CONFIRMED], Status.DONE)

    @extend_schema(summary="Bekor qilish", request=None, responses=AppointmentSerializer)
    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        return self.change_status([Status.PENDING, Status.CONFIRMED], Status.CANCELLED)

    @extend_schema(summary="Tahlil faylini yuklab olish", responses={200: OpenApiTypes.BINARY})
    @action(detail=True, methods=["get"], url_path="file")
    def download_file(self, request, pk=None):
        return send_file(self.get_object().file)
