from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("catalog", "0003_product_is_published"),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="product",
            options={
                "ordering": ["category", "name", "price"],
                "permissions": (("can_unpublish_product", "Может отменять публикацию продукта"),),
                "verbose_name": "Продукт",
                "verbose_name_plural": "Продукты",
            },
        ),
    ]
