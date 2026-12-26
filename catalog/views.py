from __future__ import annotations

from typing import Any

from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.core.exceptions import PermissionDenied
from django.core.paginator import Page
from django.db import transaction
from django.db.models import QuerySet
from django.forms import ModelForm
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils.functional import cached_property
from django.views import View
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView
from django.views.generic.detail import SingleObjectMixin

from catalog.forms import ContactForm, ProductForm
from catalog.models import Category, Contact, Product, visible_products
from catalog.services import get_cached_products, get_products_by_category


class ProductListView(ListView):
    """Подставить кэшированные товары после фильтрации и пагинации."""

    model = Product
    context_object_name = "products"
    paginate_by = 6

    def get_page_products(self, queryset: QuerySet[Product]) -> list[Product]:
        return get_cached_products(queryset)

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        queryset: QuerySet[Product] = context["products"]
        page: Page[Product] = context["page_obj"]
        products = self.get_page_products(queryset)
        page.object_list = products
        context["products"] = context["object_list"] = products
        return context


class HomeView(ProductListView):
    """Отобразить главную страницу каталога."""

    template_name = "home.html"

    def get_queryset(self) -> QuerySet[Product]:
        products_queryset = Product.objects.all()
        latest_products = list(products_queryset.order_by("-created_at", "-id").only("name")[:5])
        print("Последние 5 созданных продуктов:", latest_products)

        return visible_products(products_queryset, self.request.user).order_by("category", "name", "price", "pk")

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.order_by("name")
        return context


class CategoryProductsView(ProductListView):
    """Отобразить товары выбранной категории."""

    template_name = "category_products.html"

    @cached_property
    def category(self) -> Category:
        return get_object_or_404(Category, pk=self.kwargs["pk"])

    def get_queryset(self) -> QuerySet[Product]:
        return visible_products(get_products_by_category(self.category.pk), self.request.user)

    def get_page_products(self, queryset: QuerySet[Product]) -> list[Product]:
        return get_cached_products(queryset, category_id=self.category.pk)

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["category"] = self.category
        return context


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


class ProductVisibilityMixin(SingleObjectMixin):
    request: HttpRequest

    def get_queryset(self) -> QuerySet[Product]:
        return visible_products(super().get_queryset(), self.request.user)


class ProductDetailView(ProductVisibilityMixin, DetailView):
    """Отобразить подробную информацию о выбранном продукте."""

    model = Product
    queryset = Product.objects.select_related("category")
    template_name = "product_detail.html"
    context_object_name = "product"

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        product = self.object
        if product is not None:
            context["can_edit_product"] = product.can_be_edited_by(self.request.user)
            context["show_product_status"] = self.request.user.is_staff or context["can_edit_product"]
            context["can_delete_product"] = product.can_be_deleted_by(self.request.user)
            context["can_change_publication"] = product.can_change_publication(
                self.request.user, publish=not product.is_published
            )
        return context


class ProductCreateView(SuccessMessageMixin, CreateView):
    """Создать новый продукт на основании данных формы."""

    form_class = ProductForm
    template_name = "product_form.html"
    success_message = "Товар «%(name)s» успешно добавлен."

    def form_valid(self, form: ModelForm[Any]) -> HttpResponse:
        form.instance.owner_id = self.request.user.pk
        return super().form_valid(form)


class ProductUpdateView(SuccessMessageMixin, ProductVisibilityMixin, UpdateView):
    """Редактировать существующий товар."""

    model = Product
    form_class = ProductForm
    template_name = "product_form.html"
    success_message = "Товар «%(name)s» успешно обновлён."

    def get_object(self, queryset: QuerySet[Product] | None = None) -> Product:
        product: Product = super().get_object(queryset)
        if not product.can_be_edited_by(self.request.user):
            raise PermissionDenied("Редактировать товар может его владелец или суперпользователь.")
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


class ProductPublicationView(ProductVisibilityMixin, View):
    """Изменить статус публикации товара."""

    model = Product
    published: bool
    success_message: str

    @transaction.atomic
    def post(self, request: HttpRequest, pk: int) -> HttpResponse:
        products = self.get_queryset()
        product: Product = self.get_object(products.select_for_update())
        if not product.can_change_publication(request.user, publish=self.published):
            raise PermissionDenied("У вас нет права изменить статус публикации этого товара.")

        if product.is_published != self.published:
            product.is_published = self.published
            product.save(update_fields=("is_published", "updated_at"))
            messages.success(request, self.success_message)
            if not self.published and not products.filter(pk=pk).exists():
                return redirect("catalog:home")
        return redirect("catalog:product_detail", pk=pk)


class ProductPublishView(ProductPublicationView):
    published = True
    success_message = "Товар опубликован."


class ProductUnpublishView(ProductPublicationView):
    published = False
    success_message = "Товар снят с публикации."


class ProductDeleteView(SuccessMessageMixin, ProductVisibilityMixin, DeleteView):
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
            raise PermissionDenied("Удалить товар может его владелец, модератор каталога или суперпользователь.")
        return product
