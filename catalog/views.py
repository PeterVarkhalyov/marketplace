from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render

from catalog.forms import ContactForm
from catalog.models import Contact, Product


def home(request: HttpRequest) -> HttpResponse:
    """Отобразить главную страницу каталога."""

    latest_products = list(Product.objects.order_by("-created_at", "-id")[:5])
    print("Последние 5 созданных продуктов:", latest_products)

    return render(request, "home.html")


def contacts(request: HttpRequest) -> HttpResponse:
    """Отобразить страницу контактов и обработать форму обратной связи."""

    form = ContactForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        print(
            "Получены данные формы обратной связи:",
            {
                "name": form.cleaned_data["name"],
                "phone": form.cleaned_data["phone"],
                "message": form.cleaned_data["message"],
            },
        )
        messages.success(request, "Ваше сообщение успешно отправлено.")
        return redirect("catalog:contacts")

    contact_entries = Contact.objects.all()

    return render(request, "contacts.html", {"form": form, "contacts": contact_entries})
