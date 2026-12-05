from django.db import models

from config.settings import AUTH_USER_MODEL


class Habit(models.Model):
    """Класс описания привычки"""

    user = models.ForeignKey(
        to=AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name="Пользователь",
        related_name="habits",
        help_text="Задайте владельца привычки",
    )

    place = models.CharField(
        max_length=300, verbose_name="Место", help_text="Место, в котором необходимо выполнять привычку"
    )
    time = models.TimeField(verbose_name="Время", help_text="Время, когда необходимо выполнять привычку.")
    action = models.CharField(
        max_length=300, verbose_name="Действие", help_text="Действие, которое представляет собой привычка."
    )
    is_nice = models.BooleanField(
        default=False, verbose_name="Приятная привычка", help_text="Признак приятной привычки"
    )
    associated_habit = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Связанная привычка",
    )
    interval_days = models.PositiveSmallIntegerField(verbose_name="Периодичность в днях", default=1)
    prize = models.CharField(
        max_length=300, verbose_name="Вознаграждение", blank=True, help_text="Награда после выполнения"
    )
    time_seconds = models.PositiveSmallIntegerField(
        verbose_name="Время на выполнение (секунд)", help_text="Время на выполнение привычки в секундах"
    )
    is_public = models.BooleanField(
        default=False, verbose_name="Публичная привычка", help_text="Привычку могут видеть другие пользователи"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата последнего изменения")

    class Meta:
        verbose_name = "Привычка"
        verbose_name_plural = "Привычки"

    def __str__(self):
        return f"Я буду {self.action} в {self.time} в {self.place}"
