from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from users.models import User

from .models import Habit


class HabitCreationAPITestCase(APITestCase):
    """Класс тестов для создания привычек, проверка валидации"""

    def setUp(self):
        """Подготовка перед запуском каждого теста - создание пользователя"""
        self.user = User.objects.create(email="user@user.com")
        self.client.force_authenticate(user=self.user)

        self.url = reverse("habits:habits_create")
        self.data = {
            "action": "Наводить порядок на рабочем столе",
            "place": "Кабинет",
            "time": "17:00",
            "prize": "Выпить чашку кофе",
            "interval_days": 7,
            "time_seconds": 120,
            "is_public": True,
        }

    def test_creation_habit_ok(self):
        """Тестирование создания полезной привычки с призом согласно установленных правил"""

        response = self.client.post(self.url, self.data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        response_data = response.json()
        self.assertEqual(response_data["action"], "Наводить порядок на рабочем столе")

        # Проверка, что в базу записался именно авторизованный пользователь из запроса
        habit = Habit.objects.get(pk=response_data["id"])
        self.assertEqual(habit.user, self.user)

    def test_invalid_interval_days(self):
        """Попытка создания привычки с невалидным интервалом (8 дней)."""
        self.data["interval_days"] = 8
        response = self.client.post(self.url, self.data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("interval_days", response.data)
        self.assertEqual(
            response.json()["interval_days"],
            ["Укажите интервал в днях, от 1 до 7 дней."],
        )

    def test_invalid_time_seconds(self):
        """Попытка создания привычки с недопустимой длительностью (300 секунд)."""
        self.data["time_seconds"] = 300
        response = self.client.post(self.url, self.data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("time_seconds", response.data)
        self.assertEqual(
            response.json()["time_seconds"],
            ["Укажи время выполнения от 1 до 120 секунд."],
        )

    def test_invalid_nice_prize(self):
        """Попытка создания приятной привычки которая имеет вознаграждение"""
        self.data["is_nice"] = True
        response = self.client.post(self.url, self.data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.json()["non_field_errors"][0],
            "У приятной привычки не может быть вознаграждения или связанной привычки.",
        )

    def test_invalid_associated_habit(self):
        """Попытка создания приятной привычки которая имеет связанную привычку"""

        """Нельзя создать приятную привычку со связанной привычкой."""
        associated_habit = Habit.objects.create(
            user=self.user,
            action="Послушать музыку",
            place="Дома",
            time="18:00",
            time_seconds=60,
            is_nice=True,
        )

        self.data["is_nice"] = True
        self.data["associated_habit"] = associated_habit.pk
        del self.data["prize"]

        response = self.client.post(self.url, self.data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.json()["non_field_errors"][0],
            "У приятной привычки не может быть вознаграждения или связанной привычки.",
        )

    def test_invalid_prize_and_associated_habit(self):
        """Нельзя одновременно указать вознаграждение и связанную привычку."""
        associated_habit = Habit.objects.create(
            user=self.user,
            action="Послушать музыку",
            place="Дома",
            time="18:00",
            time_seconds=60,
            is_nice=True,
        )

        self.data["associated_habit"] = associated_habit.pk
        response = self.client.post(self.url, self.data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.json()["non_field_errors"][0],
            "не должно быть заполнено одновременно вознаграждение и связанная привычка",
        )

    def test_invalid_associated_habit_is_not_nice(self):
        """Связанная привычка должна быть приятной."""
        associated_habit = Habit.objects.create(
            user=self.user,
            action="Сделать зарядку",
            place="Дома",
            time="08:00",
            time_seconds=60,
            is_nice=False,
        )

        del self.data["prize"]
        self.data["associated_habit"] = associated_habit.pk
        response = self.client.post(self.url, self.data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.json()["non_field_errors"][0],
            "В связанные привычки могут попадать только привычки с признаком приятной привычки",
        )

    def test_update_habit_success(self):
        """Тестирование эндпоинта по внесении изменений в привычку - успешно"""

        habit = Habit.objects.create(user=self.user, **self.data)
        updating_data = {"place": "Детская"}
        update_url = reverse("habits:habits_update", kwargs={"pk": habit.pk})
        response = self.client.patch(update_url, updating_data, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()
        self.assertEqual(response_data["action"], "Наводить порядок на рабочем столе")
        self.assertEqual(response_data["place"], "Детская")

        habit.refresh_from_db()
        self.assertEqual(habit.place, "Детская")

    def test_update_habit_invalid(self):
        """Тестирование эндпоинта по внесении изменений в привычку - ошибка валидации,
        проверяем что при создании и изменении ошибки валидации одни и те же"""

        habit = Habit.objects.create(user=self.user, **self.data)
        updating_data = {"is_nice": True}
        update_url = reverse("habits:habits_update", kwargs={"pk": habit.pk})
        response = self.client.patch(update_url, updating_data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.json()["non_field_errors"][0],
            "У приятной привычки не может быть вознаграждения или связанной привычки.",
        )
