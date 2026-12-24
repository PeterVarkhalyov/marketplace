import re
from decimal import Decimal
from typing import Any

from django import forms
from django.core.exceptions import ValidationError

from catalog.models import Product

FORBIDDEN_PRODUCT_WORDS = (
    "казино",
    "криптовалюта",
    "крипта",
    "биржа",
    "дешево",
    "дёшево",
    "бесплатно",
    "обман",
    "полиция",
    "радар",
    "casino",
    "cryptocurrency",
    "cryptocurrencies",
    "crypto",
    "exchange",
    "cheap",
    "free",
    "fraud",
    "deception",
    "scam",
    "police",
    "radar",
)
FORBIDDEN_PRODUCT_WORD_PATTERN = re.compile(
    r"\b(?:" + "|".join(map(re.escape, FORBIDDEN_PRODUCT_WORDS)) + r")\b",
    re.IGNORECASE,
)


def validate_product_text(value: str | None) -> None:
    match = FORBIDDEN_PRODUCT_WORD_PATTERN.search(value or "")
    if match:
        raise ValidationError(
            "Слово «%(word)s» нельзя использовать в товаре.",
            code="forbidden_word",
            params={"word": match.group()},
        )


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
    """Форма создания и редактирования товара."""

    class Meta:
        model = Product
        fields = ("name", "description", "image", "category", "price")
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Название товара"}),
            "description": forms.Textarea(attrs={"placeholder": "Описание товара", "rows": 5}),
            "image": forms.ClearableFileInput(attrs={"accept": "image/*"}),
            "price": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
        }

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            css_class = "form-select" if isinstance(field, forms.ModelChoiceField) else "form-control"
            attrs = field.widget.attrs
            attrs["class"] = f"{attrs.get('class', '')} {css_class}".strip()

    def clean_name(self) -> str:
        name = self.cleaned_data["name"]
        validate_product_text(name)
        return name

    def clean_description(self) -> str | None:
        description = self.cleaned_data["description"]
        validate_product_text(description)
        return description

    def clean_price(self) -> Decimal:
        price: Decimal = self.cleaned_data["price"]
        if price <= 0:
            raise ValidationError("Цена товара не может быть отрицательной или нулевой.", code="negative_price")
        return price
