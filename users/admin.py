from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from users.models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Личные данные", {"fields": ("first_name", "last_name", "phone", "country", "avatar")}),
        *(DjangoUserAdmin.fieldsets or ())[2:],
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("email", "phone", "usable_password", "password1", "password2")}),
    )
    list_display = ("email", "first_name", "last_name", "phone", "country", "avatar", "is_staff")
    search_fields = ("email", "first_name", "last_name", "phone")
    ordering = ("email",)
