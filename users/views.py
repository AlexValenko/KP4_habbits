from rest_framework.generics import CreateAPIView, DestroyAPIView, RetrieveAPIView, UpdateAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated

from .models import User
from .serializers import UserOwnerSerializer, UserRegisterSerializer


class UserCreateAPIView(CreateAPIView):
    """Эндпоинт для создания пользователя"""

    serializer_class = UserRegisterSerializer
    queryset = User.objects.all()
    permission_classes = (AllowAny,)

    def perform_create(self, serializer):
        """Переопределяет метод создания пользователя, чтобы избежать конфликта из-за username = None"""
        user = serializer.save(is_active=True)
        user.set_password(user.password)
        user.save()


class UserRetrieveApiView(RetrieveAPIView):
    """Отображение данных профиля пользователя - для владельца"""

    serializer_class = UserOwnerSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class UserUpdateApiView(UpdateAPIView):
    """Позволяет просматривать и редактировать данные пользователя только владельцу."""

    serializer_class = UserOwnerSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class UserDestroyApiView(DestroyAPIView):
    """Позволяет владельцу удалить свой профиль"""

    serializer_class = UserOwnerSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user
