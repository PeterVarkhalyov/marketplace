from django import forms


class ContactForm(forms.Form):
    """Форма для отправки обращения со страницы контактов."""

    name = forms.CharField(
        label="Имя",
        max_length=100,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Ваше имя"}),
    )
    phone = forms.CharField(
        label="Телефон",
        max_length=30,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Контактный телефон"}),
    )
    message = forms.CharField(
        label="Сообщение",
        widget=forms.Textarea(attrs={"class": "form-control", "placeholder": "Ваше сообщение", "rows": 4}),
    )
