from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from .models import User


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, style={"input_type": "password"})
    role = serializers.ChoiceField(
        choices=[(role.value, role.label) for role in User.OPEN_ROLES],
        default=User.OPEN_ROLES[0].value,
    )

    class Meta:
        model = User
        fields = ["id", "username", "email", "phone", "first_name", "last_name", "role", "password"]

    def validate(self, attrs):
        # Parolni Django qoidalari bo'yicha tekshiramiz (uzunlik, soddalik va h.k.)
        data = {key: value for key, value in attrs.items() if key != "password"}
        try:
            validate_password(attrs["password"], user=User(**data))
        except Exception as error:
            raise serializers.ValidationError({"password": list(error.messages)})
        return attrs

    def create(self, validated_data):
        # create_user parolni xeshlab saqlaydi
        return User.objects.create_user(**validated_data)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "phone", "first_name", "last_name", "role", "date_joined"]
        read_only_fields = ["id", "username", "role", "date_joined"]


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True)

    def validate_old_password(self, value):
        if not self.context["request"].user.check_password(value):
            raise serializers.ValidationError("Eski parol noto'g'ri.")
        return value

    def validate_new_password(self, value):
        validate_password(value, user=self.context["request"].user)
        return value
