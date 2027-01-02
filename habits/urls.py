from django.urls import path

from habits.apps import HabitsConfig

from .views import (
    HabitCreateApiView,
    HabitDestroyAPIView,
    HabitListAPIView,
    HabitPublicListAPIView,
    HabitRetrieveApiView,
    HabitUpdateAPIView,
)

app_name = HabitsConfig.name

urlpatterns = [
    path("create/", HabitCreateApiView.as_view(), name="habits_create"),
    path("<int:pk>/", HabitRetrieveApiView.as_view(), name="habits_retrieve"),
    path("", HabitListAPIView.as_view(), name="habits_list"),
    path("public/", HabitPublicListAPIView.as_view(), name="public_habits_list"),
    path("<int:pk>/update/", HabitUpdateAPIView.as_view(), name="habits_update"),
    path("<int:pk>/delete/", HabitDestroyAPIView.as_view(), name="habits_delete"),
]
