from typing import cast

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.contrib.messages.views import SuccessMessageMixin
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.db.models import QuerySet
from django.forms import ModelForm
from django.http import HttpResponse
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.debug import sensitive_post_parameters
from django.views.generic import CreateView, UpdateView

from users.forms import EMAIL_IN_USE_MESSAGE, EmailAuthenticationForm, ProfileForm, RegistrationForm
from users.models import User


@method_decorator(sensitive_post_parameters("password1", "password2"), name="dispatch")
class RegisterView(CreateView):
    form_class = RegistrationForm
    template_name = "users/auth_form.html"
    success_url = reverse_lazy("users:login")
    extra_context = {
        "heading": "Регистрация",
        "submit_label": "Создать аккаунт",
        "alternative_url": "users:login",
        "alternative_label": "Уже есть аккаунт? Войти",
    }

    def form_valid(self, form: ModelForm) -> HttpResponse:
        email: str = form.instance.email

        def send_welcome_email() -> None:
            send_mail(
                subject="Добро пожаловать в SkyStore!",
                message="Ваш аккаунт в SkyStore создан. Войти можно по электронной почте и паролю.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
            )

        try:
            with transaction.atomic():
                response = super().form_valid(form)
                transaction.on_commit(send_welcome_email, robust=True)
        except IntegrityError:
            if not User.objects.filter(email=email).exists():
                raise
            form.add_error("email", EMAIL_IN_USE_MESSAGE)
            return self.form_invalid(form)

        messages.success(self.request, "Аккаунт создан. Войдите по электронной почте и паролю.")
        return response


class UserLoginView(LoginView):
    authentication_form = EmailAuthenticationForm
    template_name = "users/auth_form.html"
    extra_context = {
        "heading": "Вход",
        "submit_label": "Войти",
        "alternative_url": "users:register",
        "alternative_label": "Нет аккаунта? Зарегистрироваться",
    }


class ProfileUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    form_class = ProfileForm
    template_name = "users/profile_form.html"
    success_url = reverse_lazy("users:profile")
    success_message = "Профиль сохранён."

    def get_object(self, queryset: QuerySet[User] | None = None) -> User:
        return cast(User, self.request.user)
