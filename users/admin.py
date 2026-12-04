from django.contrib import admin
from config.settings import AUTH_USER_MODEL
from habits.models import Habit

@admin.register(AUTH_USER_MODEL)
class UserAdmin(admin.ModelAdmin):
    list_filter = ("id", "email")
    exclude = ("password",)

@admin.register(Habit)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("user", "place", "time", "action", "is_nice", "associated_habit", "interval_days", "prize", "time_seconds", "is_public", "created_at", "updated_at")
