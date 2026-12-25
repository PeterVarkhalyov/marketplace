from django.db import models
from django.urls import reverse


class Category(models.Model):
    name = models.CharField(
        max_length=255, unique=True, verbose_name="Категория", help_text="Введите категорию продукта"
    )
    description = models.TextField(
        verbose_name="Описание категории", help_text="Введите описание категории", blank=True, null=True
    )

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self) -> str:
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=255, verbose_name="Продукт", help_text="Введите наименование продукта")
    description = models.TextField(
        verbose_name="Описание продукта", help_text="Введите описание продукта", blank=True, null=True
    )
    image = models.ImageField(
        upload_to="catalog/image",
        blank=True,
        verbose_name="Изображение",
        help_text="Вставьте изображение, связанное с продуктом",
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        verbose_name="Категория",
        help_text="Введите категорию продукта",
        null=True,
        blank=True,
        related_name="products",
    )
    price = models.DecimalField(
        max_digits=38, decimal_places=18, verbose_name="Цена", help_text="Введите цену за единицу продукта"
    )
    is_published = models.BooleanField(default=False, verbose_name="Опубликовано")
    created_at = models.DateTimeField(
        auto_now_add=True, verbose_name="Дата создания", help_text="Дата и время создания записи"
    )
    updated_at = models.DateTimeField(
        auto_now=True, verbose_name="Дата последнего изменения", help_text="Дата и время последнего изменения записи"
    )

    class Meta:
        verbose_name = "Продукт"
        verbose_name_plural = "Продукты"
        ordering = ["category", "name", "price"]
        permissions = (("can_unpublish_product", "Может отменять публикацию продукта"),)

    def get_absolute_url(self) -> str:
        return reverse("catalog:product_detail", kwargs={"pk": self.pk})

    def __str__(self) -> str:
        return self.name


class Contact(models.Model):
    country = models.CharField(max_length=255, verbose_name="Страна", help_text="Введите страну")
    inn = models.CharField(max_length=255, verbose_name="ИНН", help_text="Введите ИНН")
    address = models.TextField(verbose_name="Адрес", help_text="Введите адрес")

    class Meta:
        verbose_name = "Контакт"
        verbose_name_plural = "Контакты"
        ordering = ["country", "inn"]

    def __str__(self) -> str:
        return f"{self.inn}, {self.country}: {self.address}"
