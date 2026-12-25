from __future__ import annotations

from typing import TYPE_CHECKING

from django.db import models

if TYPE_CHECKING:
    from django.contrib.auth.models import AnonymousUser

    from users.models import User


class BlogPost(models.Model):
    """Блоговая запись."""

    title = models.CharField(max_length=255, verbose_name="Заголовок")
    content = models.TextField(verbose_name="Содержимое")
    preview = models.ImageField(
        upload_to="blog/previews/",
        blank=True,
        verbose_name="Превью",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    is_published = models.BooleanField(default=False, verbose_name="Опубликовано")
    views_count = models.PositiveIntegerField(default=0, verbose_name="Количество просмотров")

    class Meta:
        verbose_name = "Блоговая запись"
        verbose_name_plural = "Блоговые записи"
        ordering = ("-created_at",)

    def __str__(self) -> str:
        return self.title


def can_manage_blog_content(user: User | AnonymousUser) -> bool:
    return (
        user.is_authenticated
        and user.is_active
        and (user.is_superuser or user.groups.filter(name="blog_content_manager").exists())
    )


def visible_blog_posts(queryset: models.QuerySet[BlogPost], user: User | AnonymousUser) -> models.QuerySet[BlogPost]:
    if can_manage_blog_content(user):
        return queryset
    return queryset.filter(is_published=True)
