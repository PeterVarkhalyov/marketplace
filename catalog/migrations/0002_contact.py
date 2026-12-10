from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("catalog", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Contact",
            fields=[
                (
                    "id",
                    models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID"),
                ),
                (
                    "country",
                    models.CharField(
                        help_text="Введите страну",
                        max_length=255,
                        verbose_name="Страна",
                    ),
                ),
                (
                    "inn",
                    models.CharField(
                        help_text="Введите ИНН",
                        max_length=255,
                        verbose_name="ИНН",
                    ),
                ),
                (
                    "address",
                    models.TextField(
                        help_text="Введите адрес",
                        verbose_name="Адрес",
                    ),
                ),
            ],
            options={
                "verbose_name": "Контакт",
                "verbose_name_plural": "Контакты",
                "ordering": ["country", "inn"],
            },
        ),
    ]
