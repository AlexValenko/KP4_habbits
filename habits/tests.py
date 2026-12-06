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

    def test_cannot_unset_is_nice_for_associated_habit(self):
        """Нельзя снять признак приятной привычки, пока на неё ссылается другая."""
        nice_habit = Habit.objects.create(
            user=self.user,
            action="Послушать музыку",
            place="Дома",
            time="18:00",
            time_seconds=60,
            is_nice=True,
        )

        del self.data["prize"]
        Habit.objects.create(user=self.user, associated_habit=nice_habit, **self.data)

        url = reverse("habits:habits_update", kwargs={"pk": nice_habit.pk})
        response = self.client.patch(url, {"is_nice": False}, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.json()["is_nice"][0],
            "Эта привычка используется как связанная. Сначала уберите связь.",
        )

        nice_habit.refresh_from_db()
        self.assertTrue(nice_habit.is_nice)


class HabitPermissionsAPITestCase(APITestCase):
    """Тест кейс для проверки прав доступа к привычкам"""

    def setUp(self):
        """Подготовка перед запуском каждого теста - создание пользователей, их привычек"""
        self.user1 = User.objects.create(email="user1@user.com")

        self.url = reverse("habits:habits_create")
        self.data = {
            "action": "User 1 habit 1",
            "place": "Кабинет",
            "time": "17:00",
            "prize": "Выпить чашку кофе",
            "interval_days": 7,
            "time_seconds": 120,
            "is_public": True,
        }
        self.habit1 = Habit.objects.create(user=self.user1, **self.data)

        self.data = {
            "action": "User 1 habit 2",
            "place": "Дом",
            "time": "12:00",
            "interval_days": 1,
            "time_seconds": 60,
            "is_public": False,
        }
        self.habit2 = Habit.objects.create(user=self.user1, **self.data)

        self.user2 = User.objects.create(email="user2@user.com")
        self.client.force_authenticate(user=self.user2)

        self.url = reverse("habits:habits_create")
        self.data = {
            "action": "User 2 habit 1",
            "place": "Место",
            "time": "00:00",
            "interval_days": 1,
            "time_seconds": 60,
            "is_public": True,
        }
        self.habit3 = Habit.objects.create(user=self.user2, **self.data)

    def test_list_habit_user1(self):
        """Тестирование отображения списка привычек для пользователя 1"""

        self.client.force_authenticate(user=self.user1)
        url = reverse("habits:habits_list")

        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()

        self.assertEqual(response_data["count"], 2)
        self.assertEqual(response_data["results"][0]["action"], "User 1 habit 1")
        self.assertEqual(response_data["results"][1]["action"], "User 1 habit 2")

    def test_list_habit_user2(self):
        """Тестирование отображения списка привычек для пользователя 2"""

        self.client.force_authenticate(user=self.user2)
        url = reverse("habits:habits_list")

        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()

        self.assertEqual(response_data["count"], 1)
        self.assertEqual(response_data["results"][0]["action"], "User 2 habit 1")

    def test_public_list_habit_user2(self):
        """Тестирование отображения списка публичных привычек для пользователя 2"""

        self.client.force_authenticate(user=self.user2)
        url = reverse("habits:public_habits_list")

        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()

        self.assertEqual(response_data["count"], 2)
        self.assertEqual(response_data["results"][0]["action"], "User 1 habit 1")
        self.assertEqual(response_data["results"][1]["action"], "User 2 habit 1")

    def test_user1_can_delete_his_habit(self):
        """Тестирование успешного удаления своей привычки"""
        self.client.force_authenticate(user=self.user1)
        url = reverse("habits:habits_delete", kwargs={"pk": self.habit1.pk})

        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

        # Затем проверка, что в списке осталась только одна привычка
        url = reverse("habits:habits_list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        response_data = response.json()

        self.assertEqual(response_data["count"], 1)
        self.assertEqual(response_data["results"][0]["action"], "User 1 habit 2")

    def test_user_cannot_update_another_users_habit(self):
        """Второй пользователь не может изменить привычку первого."""
        self.client.force_authenticate(user=self.user2)
        url = reverse("habits:habits_update", kwargs={"pk": self.habit1.pk})

        response = self.client.patch(url, {"place": "Детская"}, format="json")

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.habit1.refresh_from_db()
        self.assertEqual(self.habit1.place, "Кабинет")

    def test_user_cannot_delete_another_users_habit(self):
        """Второй пользователь не может удалить привычку первого."""
        self.client.force_authenticate(user=self.user2)
        url = reverse("habits:habits_delete", kwargs={"pk": self.habit1.pk})

        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertTrue(Habit.objects.filter(pk=self.habit1.pk).exists())

    def test_user_can_retrieve_own_habit(self):
        """Владелец может посмотреть свою привычку по ID."""
        self.client.force_authenticate(user=self.user1)
        url = reverse("habits:habits_retrieve", kwargs={"pk": self.habit1.pk})

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.json()["id"], self.habit1.pk)

    def test_user_cannot_retrieve_another_users_habit(self):
        """Второй пользователь не может открыть чужую привычку по ID."""
        self.client.force_authenticate(user=self.user2)
        url = reverse("habits:habits_retrieve", kwargs={"pk": self.habit1.pk})

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_habit_list_pagination(self):
        """Проверка пагинатора, limit=1 и offset=1 - пользователь получает только вторую привычку."""
        self.client.force_authenticate(user=self.user1)
        url = reverse("habits:habits_list")

        response = self.client.get(url, {"limit": 1, "offset": 1})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.json()

        self.assertEqual(data["count"], 2)
        self.assertEqual(len(data["results"]), 1)
        self.assertEqual(data["results"][0]["id"], self.habit2.pk)
