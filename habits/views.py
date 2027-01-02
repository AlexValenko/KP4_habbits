from rest_framework.generics import CreateAPIView, DestroyAPIView, ListAPIView, RetrieveAPIView, UpdateAPIView
from rest_framework.permissions import IsAuthenticated

from habits.models import Habit
from habits.serializers import HabitSerializer


class HabitCreateApiView(CreateAPIView):
    """Контроллер для создания привычек. Только для авторизованных пользователей"""

    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        """Присваивает текущего пользователя полю user при создании"""
        serializer.save(user=self.request.user)


class HabitRetrieveApiView(RetrieveAPIView):
    """Контроллер для просмотра деталей привычки. Только для владельца"""

    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Выбирает только привычки текущего пользователя"""
        if getattr(self, "swagger_fake_view", False):
            return Habit.objects.none()

        return Habit.objects.filter(user=self.request.user)


class HabitListAPIView(ListAPIView):
    """Контроллер для просмотра списка своих привычек"""

    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Выбирает только привычки текущего пользователя"""
        if getattr(self, "swagger_fake_view", False):
            return Habit.objects.none()

        return Habit.objects.filter(user=self.request.user).order_by("created_at", "pk")


class HabitUpdateAPIView(UpdateAPIView):
    """Позволяет владельцу редактировать свою привычку"""

    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Выбирает только привычки текущего пользователя"""
        if getattr(self, "swagger_fake_view", False):
            return Habit.objects.none()

        return Habit.objects.filter(user=self.request.user)


class HabitDestroyAPIView(DestroyAPIView):
    """Позволяет владельцу удалить свою привычку"""

    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Выбирает только привычки текущего пользователя"""
        if getattr(self, "swagger_fake_view", False):
            return Habit.objects.none()

        return Habit.objects.filter(user=self.request.user)


class HabitPublicListAPIView(ListAPIView):
    """Контроллер для просмотра списка всех публичных привычек"""

    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Выбирает все публичные привычки."""
        return Habit.objects.filter(is_public=True).order_by("created_at", "pk")
