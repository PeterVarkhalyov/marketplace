from decimal import Decimal
from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from catalog.models import Category, Product


class AddTestProductsCommandTest(TestCase):
    def setUp(self) -> None:
        old_category = Category.objects.create(name="Старая категория")
        Product.objects.create(
            name="Старый продукт",
            category=old_category,
            price=Decimal("100.00"),
        )

    def test_command_replaces_catalog_data(self) -> None:
        output = StringIO()

        call_command("add_test_products", stdout=output)

        self.assertEqual(Category.objects.count(), 3)
        self.assertEqual(Product.objects.count(), 5)
        self.assertFalse(Category.objects.filter(name="Старая категория").exists())
        self.assertFalse(Product.objects.filter(name="Старый продукт").exists())
        self.assertIn("создано категорий — 3, продуктов — 5", output.getvalue())

    def test_command_can_be_run_repeatedly(self) -> None:
        call_command("add_test_products", stdout=StringIO())
        call_command("add_test_products", stdout=StringIO())

        self.assertEqual(Category.objects.count(), 3)
        self.assertEqual(Product.objects.count(), 5)
