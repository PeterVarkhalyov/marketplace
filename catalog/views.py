from django.contrib import messages
from django.core.paginator import Paginator
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from catalog.forms import ContactForm, ProductForm
from catalog.models import Contact, Product


def home(request: HttpRequest) -> HttpResponse:
    """Отобразить главную страницу каталога."""

    products_queryset = Product.objects.all()
    latest_products = list(products_queryset.order_by("-created_at", "-id")[:5])
    print("Последние 5 созданных продуктов:", latest_products)

    paginator = Paginator(products_queryset.select_related("category"), 6)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "home.html", {"products": page_obj, "page_obj": page_obj})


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


def product_detail(request: HttpRequest, pk: int) -> HttpResponse:
    """Отобразить подробную информацию о выбранном продукте."""

    product = get_object_or_404(Product.objects.select_related("category"), pk=pk)

    return render(request, "product_detail.html", {"product": product})


def product_create(request: HttpRequest) -> HttpResponse:
    """Создать новый продукт на основании данных формы."""

    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
    else:
        form = ProductForm()

    if request.method == "POST" and form.is_valid():
        product = form.save()
        messages.success(request, f"Товар «{product.name}» успешно добавлен.")
        return redirect("catalog:product_detail", pk=product.pk)

    return render(request, "product_form.html", {"form": form})
