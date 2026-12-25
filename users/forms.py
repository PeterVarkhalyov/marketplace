from typing import Any

from django import forms
from django.contrib.auth.forms import AuthenticationForm, BaseUserCreationForm

from users.models import User

EMAIL_IN_USE_MESSAGE = "Пользователь с таким email уже существует."


class RegistrationForm(BaseUserCreationForm):
    class Meta:
        model = User
        fields = ("email",)
        labels = {"email": "Электронная почта"}
        widgets = {"email": forms.EmailInput(attrs={"autocomplete": "email"})}
        error_messages = {"email": {"unique": EMAIL_IN_USE_MESSAGE}}

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.fields["password1"].label = "Пароль"
        self.fields["password2"].label = "Повторите пароль"
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"


class EmailAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(
        label="Электронная почта",
        widget=forms.EmailInput(attrs={"class": "form-control", "autocomplete": "username", "autofocus": True}),
    )
    password = forms.CharField(
        label="Пароль",
        strip=False,
        widget=forms.PasswordInput(attrs={"class": "form-control", "autocomplete": "current-password"}),
    )
    error_messages = {
        "invalid_login": "Неверная электронная почта или пароль.",
        "inactive": "Учётная запись неактивна.",
    }

    def clean_username(self) -> str:
        return User.objects.normalize_email(self.cleaned_data["username"])


class AvatarInput(forms.ClearableFileInput):
    template_name = "catalog/widgets/product_image_input.html"
    initial_text = "Текущий аватар"
    clear_checkbox_label = "Убрать аватар"


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "phone", "country", "avatar")
        labels = {"first_name": "Имя", "last_name": "Фамилия"}
        widgets = {
            "first_name": forms.TextInput(attrs={"autocomplete": "given-name"}),
            "last_name": forms.TextInput(attrs={"autocomplete": "family-name"}),
            "phone": forms.TextInput(attrs={"type": "tel", "autocomplete": "tel"}),
            "country": forms.TextInput(attrs={"autocomplete": "country-name"}),
            "avatar": AvatarInput(attrs={"accept": "image/*"}),
        }
        error_messages = {"avatar": {"invalid_image": "Загрузите корректное изображение."}}

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

    def save(self, commit: bool = True) -> User:
        user: User = super().save(commit=False)
        if commit and self.changed_data:
            user.save(update_fields=self.changed_data)
        return user
