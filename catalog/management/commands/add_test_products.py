from typing import Any

from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Category, Product


class Command(BaseCommand):
    help = "Удаляет текущие данные каталога и добавляет тестовые продукты"

    @transaction.atomic
    def handle(self, *args: Any, **options: Any) -> None:
        Product.objects.all().delete()
        Category.objects.all().delete()

        call_command("loaddata", "catalog_test_data", verbosity=0)

        categories_count = Category.objects.count()
        products_count = Product.objects.count()

        self.stdout.write(
            self.style.SUCCESS(
                f"Каталог обновлён: создано категорий — {categories_count}, продуктов — {products_count}."
            )
        )
