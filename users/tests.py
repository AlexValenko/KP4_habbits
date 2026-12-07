from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from users.models import User


class UsersAPITestCase(APITestCase):
    """Класс тестов для проверки основных операций с пользователями"""

    def test_guest_can_register(self):
        """Тестирование регистрации нового пользователя"""
        url = reverse("users:register")
        data = {"email": "alex@example.com", "password": "TestPass123!"}

        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email=data["email"])
        self.assertTrue(user.check_password(data["password"]))
        # Проверка, что пользователь не супер, не стафф, активный
        self.assertEqual(user.is_staff, False)
        self.assertEqual(user.is_superuser, False)
        self.assertEqual(user.is_active, True)

    def test_registered_user_gets_token(self):
        """ПРоверка, что зарегистрированный пользователь получит токены"""
        data = {"email": "alex@example.com", "password": "TestPass123!"}
        user = User(email=data["email"])
        user.set_password(data["password"])
        user.save()

        url = reverse("users:login")
        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(set(response.data), {"refresh", "access"})

        for key in ("refresh", "access"):
            token = response.data[key]
            self.assertIsInstance(token, str)
            self.assertTrue(token, msg=f"Поле {key} содержит пустую строку")

    def test_user_can_add_telegram_chat_id(self):
        """Тестирование внесения изменений в профиль пользователя"""
        user = User.objects.create(email="alex@example.com")
        self.client.force_authenticate(user=user)

        url = reverse("users:users_update")
        response = self.client.patch(url, {"telegram_chat_id": 156250000}, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        user.refresh_from_db()
        self.assertEqual(user.telegram_chat_id, 156250000)

    def test_user_can_view_own_profile(self):
        """Пользователь может посмотреть свой профиль."""
        user = User.objects.create(email="alex@example.com")
        self.client.force_authenticate(user=user)

        url = reverse("users:users_retrieve")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], user.pk)
        self.assertEqual(response.data["email"], user.email)

    def test_user_can_delete_own_profile(self):
        """Пользователь может удалить свой профиль."""
        user = User.objects.create(email="alex@example.com")
        self.client.force_authenticate(user=user)

        url = reverse("users:users_delete")
        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(User.objects.filter(pk=user.pk).exists())
