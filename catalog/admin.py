from __future__ import annotations

from django.contrib import admin
from django.db.models import QuerySet
from django.forms import ModelForm
from django.http import HttpRequest

from catalog.forms import ProductForm
from catalog.models import Category, Contact, Product, visible_products


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
    )
    search_fields = (
        "name",
        "description",
    )


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    form = ProductForm
    list_display = ("id", "name", "price", "category", "owner")
    list_select_related = ("category", "owner")
    list_filter = ("category",)
    search_fields = (
        "name",
        "description",
    )

    def get_queryset(self, request: HttpRequest) -> QuerySet[Product]:
        return visible_products(super().get_queryset(request), request.user)

    def save_model(self, request: HttpRequest, obj: Product, form: ModelForm[Product], change: bool) -> None:
        if not change:
            obj.owner_id = request.user.pk
        super().save_model(request, obj, form, change)

    def has_change_permission(self, request: HttpRequest, obj: Product | None = None) -> bool:
        return super().has_change_permission(request, obj) and (obj is None or obj.can_be_edited_by(request.user))

    def has_delete_permission(self, request: HttpRequest, obj: Product | None = None) -> bool:
        if obj is None:
            return super().has_delete_permission(request, obj)
        return obj.can_be_deleted_by(request.user)


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ("id", "country", "inn", "address")
    search_fields = ("country", "inn", "address")
