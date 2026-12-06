from rest_framework import serializers

from .models import User


class UserRegisterSerializer(serializers.ModelSerializer):
    """Сериализатор для регистрации пользователя"""

    class Meta:
        model = User
        fields = ("id", "email", "password")
        extra_kwargs = {"password": {"write_only": True}}


class UserOwnerSerializer(serializers.ModelSerializer):
    """Сериализатор для отображения данных владельцу профиля"""

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "phone_number",
            "telegram_chat_id",
            "first_name",
            "last_name",
            "is_active",
            "is_staff",
            "date_joined",
        )
        read_only_fields = ("is_staff", "is_active", "date_joined")
