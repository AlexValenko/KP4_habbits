from django.urls import path
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from users.apps import UsersConfig
from users.views import UserCreateAPIView, UserDestroyApiView, UserRetrieveApiView, UserUpdateApiView

app_name = UsersConfig.name

urlpatterns = [
    # регистрация пользователей и авторизация JWT
    path("register/", UserCreateAPIView.as_view(), name="register"),
    path("me/", UserRetrieveApiView.as_view(), name="users_retrieve"),
    path("me/update/", UserUpdateApiView.as_view(), name="users_update"),
    path("me/delete/", UserDestroyApiView.as_view(), name="users_delete"),
    path("login/", TokenObtainPairView.as_view(permission_classes=(AllowAny,)), name="login"),
    path("token/refresh/", TokenRefreshView.as_view(permission_classes=(AllowAny,)), name="token_refresh"),
]
