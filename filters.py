import django_filters as filters

from .models import Appointment, Doctor


class DoctorFilter(filters.FilterSet):
    price_max = filters.NumberFilter(field_name="price", lookup_expr="lte")
    experience_min = filters.NumberFilter(field_name="experience", lookup_expr="gte")

    class Meta:
        model = Doctor
        fields = ["specialty"]


class AppointmentFilter(filters.FilterSet):
    date_from = filters.DateFilter(field_name="date", lookup_expr="gte")
    date_to = filters.DateFilter(field_name="date", lookup_expr="lte")

    class Meta:
        model = Appointment
        fields = ["doctor", "status", "date"]
