from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LogoutView
from django.urls import path

from users.views import ProfileUpdateView, RegisterView, UserLoginView

app_name = "users"

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", UserLoginView.as_view(), name="login"),
    path("logout/", login_required(LogoutView.as_view(next_page="catalog:home")), name="logout"),
    path("profile/", login_required(ProfileUpdateView.as_view()), name="profile"),
]
