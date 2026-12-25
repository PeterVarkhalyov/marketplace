import re
from decimal import Decimal
from pathlib import Path
from typing import Any

from django import forms
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files import File

from catalog.models import Product

PRODUCT_IMAGE_MAX_SIZE = 5 * 1024 * 1024
PRODUCT_IMAGE_EXTENSIONS = {
    "image/jpeg": {".jpg", ".jpeg"},
    "image/webp": {".webp"},
    "image/png": {".png"},
}


def validate_product_text(value: str | None) -> None:
    words: tuple[str, ...] = settings.FORBIDDEN_PRODUCT_WORDS
    if not value or not words:
        return

    pattern = r"\b(?:" + "|".join(map(re.escape, words)) + r")\b"
    match = re.search(pattern, value, re.IGNORECASE)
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


class ProductImageInput(forms.ClearableFileInput):
    template_name = "catalog/widgets/product_image_input.html"
    initial_text = "Текущее изображение"
    clear_checkbox_label = "Убрать изображение у товара"


class ProductImageField(forms.ImageField):
    default_error_messages = {"invalid_image": "Файл повреждён или не является изображением."}

    def to_python(self, data: File | None) -> File | None:
        size = getattr(data, "size", None)
        if size is not None and size > PRODUCT_IMAGE_MAX_SIZE:
            raise ValidationError("Размер изображения не должен превышать 5 МБ.", code="image_too_large")

        image_file = super().to_python(data)
        if image_file is None:
            return None

        # Django определяет тип контента с помощью Pillow во время валидации изображений.
        image_type = getattr(image_file, "content_type", None)
        allowed_extensions = PRODUCT_IMAGE_EXTENSIONS.get(image_type) if isinstance(image_type, str) else None
        if allowed_extensions is None:
            raise ValidationError("Загрузите изображение в формате JPEG, WebP или PNG.", code="invalid_image_format")

        if Path(image_file.name or "").suffix.lower() not in allowed_extensions:
            raise ValidationError(
                "Расширение файла должно соответствовать формату изображения.", code="invalid_image_extension"
            )
        return image_file


class ProductForm(forms.ModelForm):
    """Форма создания и редактирования товара."""

    class Meta:
        model = Product
        fields = ("name", "description", "image", "category", "price")
        field_classes = {"image": ProductImageField}
        help_texts = {"image": "JPEG, WebP или PNG. До 5 МБ."}
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Название товара"}),
            "description": forms.Textarea(attrs={"placeholder": "Описание товара", "rows": 5}),
            "image": ProductImageInput(attrs={"accept": ",".join(PRODUCT_IMAGE_EXTENSIONS)}),
            "price": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
        }

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            css_class = "form-select" if isinstance(field, forms.ModelChoiceField) else "form-control"
            attrs = field.widget.attrs
            attrs["class"] = f"{attrs.get('class', '')} {css_class}".strip()

    def clean_name(self) -> str:
        name: str = self.cleaned_data["name"]
        validate_product_text(name)
        return name

    def clean_description(self) -> str | None:
        description: str = self.cleaned_data["description"]
        validate_product_text(description)
        return description

    def clean_price(self) -> Decimal:
        price: Decimal = self.cleaned_data["price"]
        if price <= 0:
            raise ValidationError("Цена товара не может быть отрицательной или нулевой.", code="negative_price")
        return price
