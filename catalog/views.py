from typing import Any

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView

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


class ProductDetailView(LoginRequiredMixin, DetailView):
    """Отобразить подробную информацию о выбранном продукте."""

    model = Product
    queryset = Product.objects.select_related("category")
    template_name = "product_detail.html"
    context_object_name = "product"


class ProductCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    """Создать новый продукт на основании данных формы."""

    form_class = ProductForm
    template_name = "product_form.html"
    success_message = "Товар «%(name)s» успешно добавлен."


class ProductUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    """Редактировать существующий товар."""

    model = Product
    form_class = ProductForm
    template_name = "product_form.html"
    success_message = "Товар «%(name)s» успешно обновлён."


class ProductDeleteView(LoginRequiredMixin, SuccessMessageMixin, DeleteView):
    """Удалить товар после отправки формы подтверждения."""

    model = Product
    template_name = "product_confirm_delete.html"
    context_object_name = "product"
    http_method_names = ["get", "post", "head", "options"]
    success_url = reverse_lazy("catalog:home")
    success_message = "Товар удалён."
