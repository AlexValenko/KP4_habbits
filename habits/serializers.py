from rest_framework import serializers

from habits.models import Habit


class HabitSerializer(serializers.ModelSerializer):
    """Сериализатор для описания привычек пользователя"""

    class Meta:
        model = Habit
        fields = (
            "id",
            "place",
            "time",
            "action",
            "is_nice",
            "associated_habit",
            "interval_days",
            "prize",
            "time_seconds",
            "is_public",
        )

    def validate_interval_days(self, value):
        """Интервалом может быть только целое число дней от 1 до 7"""
        if not 1 <= value <= 7:
            raise serializers.ValidationError("Укажите интервал в днях, от 1 до 7 дней.")
        return value

    def validate_time_seconds(self, value):
        """Время выполнения может быть только целым числом в секундах от 1 до 120"""
        if not 1 <= value <= 120:
            raise serializers.ValidationError("Укажи время выполнения от 1 до 120 секунд.")
        return value

    def validate_is_nice(self, value):
        """Запрещает снимать признак приятной привычки, пока на неё есть ссылки."""
        if self.instance and self.instance.is_nice and not value:
            if Habit.objects.filter(associated_habit=self.instance).exists():
                raise serializers.ValidationError("Эта привычка используется как связанная. Сначала уберите связь.")
        return value

    def validate(self, attrs):
        """Валидатор, проверяет, что:
        в модели не должно быть заполнено одновременно и поле вознаграждения, и поле связанной привычки.
        В связанные привычки могут попадать только привычки с признаком приятной привычки.
        У приятной привычки не может быть вознаграждения или связанной привычки."""
        prize = attrs.get("prize", getattr(self.instance, "prize", ""))
        associated_habit = attrs.get("associated_habit", getattr(self.instance, "associated_habit", None))
        is_nice = attrs.get("is_nice", getattr(self.instance, "is_nice", False))

        if is_nice and (prize or associated_habit):
            raise serializers.ValidationError(
                "У приятной привычки не может быть вознаграждения или связанной привычки."
            )
        if prize and associated_habit:
            raise serializers.ValidationError(
                "не должно быть заполнено одновременно вознаграждение и связанная привычка"
            )
        if associated_habit:
            if not associated_habit.is_nice:
                raise serializers.ValidationError(
                    "В связанные привычки могут попадать только привычки с признаком приятной привычки"
                )
        return attrs
