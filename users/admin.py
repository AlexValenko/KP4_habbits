from django.contrib import admin

from habits.models import Habit
from users.models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_filter = ("id", "email")
    exclude = ("password",)


@admin.register(Habit)
class LessonAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "place",
        "time",
        "action",
        "is_nice",
        "associated_habit",
        "interval_days",
        "prize",
        "time_seconds",
        "is_public",
        "created_at",
        "updated_at",
    )
