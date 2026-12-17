from django.urls import path
from drf_spectacular.utils import extend_schema
from rest_framework_simplejwt.views import TokenBlacklistView, TokenRefreshView

from . import views

refresh_view = extend_schema(tags=["auth"], summary="Access tokenni yangilash")(TokenRefreshView)
logout_view = extend_schema(tags=["auth"], summary="Chiqish (refresh token bekor qilinadi)")(
    TokenBlacklistView
)

urlpatterns = [
    path("register/", views.RegisterView.as_view(), name="register"),
    path("login/", views.JWTLoginView.as_view(), name="jwt-login"),
    path("refresh/", refresh_view.as_view(), name="jwt-refresh"),
    path("logout/", logout_view.as_view(), name="jwt-logout"),
    path("token/", views.TokenLoginView.as_view(), name="token-login"),
    path("me/", views.MeView.as_view(), name="me"),
    path("change-password/", views.ChangePasswordView.as_view(), name="change-password"),
]
