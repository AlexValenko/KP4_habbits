import json
from datetime import timedelta

from celery import shared_task
from django.conf import settings
from django.utils import timezone
from django_celery_beat.models import CrontabSchedule, PeriodicTask

from habits.models import Habit
from habits.services import send_telegram_message


@shared_task
def send_habit_reminder(habit_id):
    """Отправляет владельцу напоминание о привычке."""
    habit = Habit.objects.select_related("user").filter(pk=habit_id).first()

    if habit is None or not habit.user.telegram_chat_id:
        return

    created = timezone.localtime(habit.created_at)
    first_day = created.date()

    if created.time().replace(second=0, microsecond=0) > habit.time.replace(second=0, microsecond=0):
        first_day += timedelta(days=1)

    days_passed = (timezone.localdate() - first_day).days

    if days_passed < 0 or days_passed % habit.interval_days != 0:
        return

    text = f'Напоминание о вашей привычке: "Я буду {habit.action} в {habit.time} в {habit.place}."'
    send_telegram_message(habit.user.telegram_chat_id, text)


@shared_task
def sync_habit_schedules():
    """Создаёт и обновляет расписания привычек, удаляет устаревшие."""
    habits = Habit.objects.filter(user__telegram_chat_id__isnull=False)
    active_names = []

    for habit in habits:
        name = f"habit-reminder-{habit.pk}"
        active_names.append(name)

        schedule, _ = CrontabSchedule.objects.get_or_create(
            minute=str(habit.time.minute),
            hour=str(habit.time.hour),
            day_of_week="*",
            day_of_month="*",
            month_of_year="*",
            timezone=settings.TIME_ZONE,
        )

        PeriodicTask.objects.update_or_create(
            name=name,
            defaults={
                "crontab": schedule,
                "task": "habits.tasks.send_habit_reminder",
                "args": json.dumps([habit.pk]),
            },
        )

    PeriodicTask.objects.filter(
        name__startswith="habit-reminder-",
    ).exclude(name__in=active_names).delete()
