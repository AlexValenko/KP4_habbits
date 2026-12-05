from django.urls import path
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from users.apps import UsersConfig
from users.views import UserCreateAPIView, UserUpdateApiView, UserRetrieveApiView

app_name = UsersConfig.name

urlpatterns = [
    # path("", UserListApiView.as_view(), name="users_list"),
    # Закомментировал создание пользователя, т.к. нет метода создания пароля и по заданию создание юзера не требуется
    # path("create/", UserCreateApiView.as_view(), name="users_create"),
    # path("<int:pk>/", UserRetrieveApiView.as_view(), name="users_retrieve"),
    # path("<int:pk>/update/", UserUpdateApiView.as_view(), name="users_update"),
    # path("<int:pk>/delete/", UserDestroyApiView.as_view(), name="users_delete"),

    # регистрация пользователей и авторизация JWT
    path("register/", UserCreateAPIView.as_view(), name="register"),
    path("me/", UserRetrieveApiView.as_view(), name="users_retrieve"),
    path("me/update/", UserUpdateApiView.as_view(), name="users_update"),
    path("login/", TokenObtainPairView.as_view(permission_classes=(AllowAny,)), name="login"),
    path("token/refresh/", TokenRefreshView.as_view(permission_classes=(AllowAny,)), name="token_refresh"),
]
