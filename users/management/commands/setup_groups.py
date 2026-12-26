from typing import Any

from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

GROUP_PERMISSIONS = {
    "product_moderator": ("catalog", "product", ("can_unpublish_product", "delete_product")),
    "blog_content_manager": (
        "blog",
        "blogpost",
        ("view_blogpost", "add_blogpost", "change_blogpost", "delete_blogpost"),
    ),
}


class Command(BaseCommand):
    help = "Создаёт группы модераторов каталога и менеджеров блога и назначает им права."
    requires_migrations_checks = True

    def handle(self, *args: Any, **options: Any) -> None:
        with transaction.atomic():
            for group_name, (app_label, model, codenames) in GROUP_PERMISSIONS.items():
                permissions = {
                    permission.codename: permission
                    for permission in Permission.objects.filter(
                        content_type__app_label=app_label,
                        content_type__model=model,
                        codename__in=codenames,
                    )
                }
                missing = sorted(set(codenames) - permissions.keys())
                if missing:
                    missing_names = ", ".join(f"{app_label}.{codename}" for codename in missing)
                    raise CommandError(f"Отсутствуют права {missing_names}. Сначала выполните `manage.py migrate`.")

                group, _ = Group.objects.get_or_create(name=group_name)
                group.permissions.add(*permissions.values())

        self.stdout.write(self.style.SUCCESS(f"Настроены группы {', '.join(GROUP_PERMISSIONS)}."))
