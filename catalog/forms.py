from django import forms

from catalog.models import Product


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


class ProductForm(forms.ModelForm):
    """Форма создания нового продукта."""

    class Meta:
        model = Product
        fields = ("name", "description", "image", "category", "price")
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Название товара"}),
            "description": forms.Textarea(
                attrs={"class": "form-control", "placeholder": "Описание товара", "rows": 5}
            ),
            "image": forms.ClearableFileInput(attrs={"class": "form-control", "accept": "image/*"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "price": forms.NumberInput(attrs={"class": "form-control", "min": "0", "step": "0.01"}),
        }
