from typing import Any

from django.contrib import messages
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import CreateView, DetailView, ListView, TemplateView

from catalog.forms import ContactForm, ProductForm
from catalog.models import Contact, Product


class HomeView(ListView):
    """Отобразить главную страницу каталога."""

    model = Product
    template_name = "home.html"
    context_object_name = "products"
    paginate_by = 6

    def get_queryset(self) -> QuerySet[Product]:
        products_queryset = Product.objects.all()
        latest_products = list(products_queryset.order_by("-created_at", "-id")[:5])
        print("Последние 5 созданных продуктов:", latest_products)

        return products_queryset.select_related("category")


class ContactsView(TemplateView):
    """Отобразить страницу контактов и обработать форму обратной связи."""

    template_name = "contacts.html"

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context.setdefault("form", ContactForm())
        context["contacts"] = Contact.objects.all()
        return context

    def post(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        form = ContactForm(request.POST)

        if form.is_valid():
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

        return self.render_to_response(self.get_context_data(form=form))


class ProductDetailView(DetailView):
    """Отобразить подробную информацию о выбранном продукте."""

    model = Product
    queryset = Product.objects.select_related("category")
    template_name = "product_detail.html"
    context_object_name = "product"


class ProductCreateView(CreateView):
    """Создать новый продукт на основании данных формы."""

    form_class = ProductForm
    template_name = "product_form.html"

    def form_valid(self, form: ProductForm) -> HttpResponse:
        response = super().form_valid(form)
        messages.success(self.request, f"Товар «{self.object.name}» успешно добавлен.")
        return response

    def get_success_url(self) -> str:
        return reverse("catalog:product_detail", kwargs={"pk": self.object.pk})
