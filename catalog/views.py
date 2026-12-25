from __future__ import annotations

from typing import Any

from django.contrib import messages
from django.contrib.auth.mixins import PermissionRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import QuerySet
from django.db.models.functions import Now
from django.forms import ModelForm
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views import View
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

        if not self.request.user.is_authenticated:
            products_queryset = products_queryset.filter(is_published=True)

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

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        product = self.object
        if product is not None:
            context["can_edit_product"] = product.is_owned_by(self.request.user)
            context["can_delete_product"] = product.can_be_deleted_by(self.request.user)
        return context


class ProductCreateView(SuccessMessageMixin, CreateView):
    """Создать новый продукт на основании данных формы."""

    form_class = ProductForm
    template_name = "product_form.html"
    success_message = "Товар «%(name)s» успешно добавлен."

    def form_valid(self, form: ModelForm[Any]) -> HttpResponse:
        form.instance.owner_id = self.request.user.pk
        return super().form_valid(form)


class ProductUpdateView(SuccessMessageMixin, UpdateView):
    """Редактировать существующий товар."""

    model = Product
    form_class = ProductForm
    template_name = "product_form.html"
    success_message = "Товар «%(name)s» успешно обновлён."

    def get_object(self, queryset: QuerySet[Product] | None = None) -> Product:
        product: Product = super().get_object(queryset)
        if not product.is_owned_by(self.request.user):
            raise PermissionDenied("Редактировать товар может только его владелец.")
        return product

    def get_queryset(self) -> QuerySet[Product]:
        queryset = super().get_queryset()
        if self.request.method in ("POST", "PUT"):
            # Форма сохраняет объект целиком, поэтому блокируем строку до завершения редактирования.
            return queryset.select_for_update()
        return queryset

    @transaction.atomic
    def post(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        return super().post(request, *args, **kwargs)


class ProductPublicationView(PermissionRequiredMixin, View):
    """Изменить статус публикации товара."""

    published: bool
    success_message: str

    def post(self, request: HttpRequest, pk: int) -> HttpResponse:
        products = Product.objects.filter(pk=pk)
        if products.filter(is_published=not self.published).update(is_published=self.published, updated_at=Now()):
            messages.success(request, self.success_message)
        elif not products.exists():
            raise Http404("Товар не найден.")
        return redirect("catalog:product_detail", pk=pk)


class ProductPublishView(ProductPublicationView):
    permission_required = "catalog.change_product"
    published = True
    success_message = "Товар опубликован."


class ProductUnpublishView(ProductPublicationView):
    permission_required = "catalog.can_unpublish_product"
    published = False
    success_message = "Товар снят с публикации."


class ProductDeleteView(SuccessMessageMixin, DeleteView):
    """Удалить товар после отправки формы подтверждения."""

    model = Product
    template_name = "product_confirm_delete.html"
    context_object_name = "product"
    http_method_names = ["get", "post", "head", "options"]
    success_url = reverse_lazy("catalog:home")
    success_message = "Товар удалён."

    def get_object(self, queryset: QuerySet[Product] | None = None) -> Product:
        product: Product = super().get_object(queryset)
        if not product.can_be_deleted_by(self.request.user):
            raise PermissionDenied("Удалить товар может его владелец или модератор каталога.")
        return product
