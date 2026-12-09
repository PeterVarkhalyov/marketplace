from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render

from catalog.forms import ContactForm


def home(request: HttpRequest) -> HttpResponse:
    """Отобразить главную страницу каталога."""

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

    return render(request, "contacts.html", {"form": form})
