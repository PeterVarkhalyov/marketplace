from django.contrib import admin
from django.db.models import QuerySet
from django.http import HttpRequest

from blog.models import BlogPost, can_manage_blog_content, visible_blog_posts


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    """Настройки отображения блоговых записей в админке."""

    list_display = ("id", "title", "is_published", "created_at", "views_count")
    list_filter = ("is_published", "created_at")
    search_fields = ("title", "content")
    readonly_fields = ("created_at", "views_count")

    def get_queryset(self, request: HttpRequest) -> QuerySet[BlogPost]:
        return visible_blog_posts(super().get_queryset(request), request.user)

    def has_add_permission(self, request: HttpRequest) -> bool:
        return can_manage_blog_content(request.user) and super().has_add_permission(request)

    def has_change_permission(self, request: HttpRequest, obj: BlogPost | None = None) -> bool:
        return can_manage_blog_content(request.user) and super().has_change_permission(request, obj)

    def has_delete_permission(self, request: HttpRequest, obj: BlogPost | None = None) -> bool:
        return can_manage_blog_content(request.user) and super().has_delete_permission(request, obj)
