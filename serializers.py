from rest_framework import serializers

from .models import Appointment, Doctor, Specialty
from .slots import free_slots


class SpecialtySerializer(serializers.ModelSerializer):
    class Meta:
        model = Specialty
        fields = ["id", "name"]


class DoctorSerializer(serializers.ModelSerializer):
    specialty_name = serializers.CharField(source="specialty.name", read_only=True)

    class Meta:
        model = Doctor
        fields = [
            "id", "full_name", "specialty", "specialty_name", "room", "experience", "price", "photo",
        ]


class FreeSlotsSerializer(serializers.Serializer):
    date = serializers.DateField()
    slots = serializers.ListField(child=serializers.TimeField(format="%H:%M"))


class AppointmentSerializer(serializers.ModelSerializer):
    doctor = serializers.PrimaryKeyRelatedField(queryset=Doctor.objects.filter(is_active=True))
    doctor_name = serializers.CharField(source="doctor.full_name", read_only=True)
    patient_name = serializers.CharField(source="patient.username", read_only=True)
    time = serializers.TimeField(format="%H:%M", help_text="Masalan: 10:30")
    has_file = serializers.SerializerMethodField()

    class Meta:
        model = Appointment
        fields = [
            "id", "doctor", "doctor_name", "patient_name", "date", "time", "complaint",
            "file", "has_file", "status", "created_at",
        ]
        read_only_fields = ["status", "created_at"]
        extra_kwargs = {"file": {"write_only": True}}
        validators = []  # vaqt bandligini pastda o'zimiz tekshiramiz

    def get_has_file(self, appointment) -> bool:
        return bool(appointment.file)

    def validate(self, attrs):
        if attrs["time"] not in free_slots(attrs["doctor"], attrs["date"]):
            raise serializers.ValidationError({"time": "Bu vaqt band yoki ish vaqtiga kirmaydi."})
        same_time = Appointment.objects.filter(
            patient=self.context["request"].user, date=attrs["date"], time=attrs["time"]
        ).exclude(status=Appointment.Status.CANCELLED)
        if same_time.exists():
            raise serializers.ValidationError({"time": "Shu vaqtda sizda boshqa qabul bor."})
        return attrs
