from django.contrib.auth.decorators import login_required
from django.urls import path

from catalog.apps import CatalogConfig
from catalog.views import (
    CategoryProductsView,
    ContactsView,
    HomeView,
    ProductCreateView,
    ProductDeleteView,
    ProductDetailView,
    ProductPublishView,
    ProductUnpublishView,
    ProductUpdateView,
)

app_name = CatalogConfig.name

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("categories/<int:pk>/", CategoryProductsView.as_view(), name="category_products"),
    path("contacts/", ContactsView.as_view(), name="contacts"),
    path("products/create/", login_required(ProductCreateView.as_view()), name="product_create"),
    path("products/<int:pk>/", login_required(ProductDetailView.as_view()), name="product_detail"),
    path("products/<int:pk>/edit/", login_required(ProductUpdateView.as_view()), name="product_update"),
    path("products/<int:pk>/publish/", login_required(ProductPublishView.as_view()), name="product_publish"),
    path("products/<int:pk>/unpublish/", login_required(ProductUnpublishView.as_view()), name="product_unpublish"),
    path("products/<int:pk>/delete/", login_required(ProductDeleteView.as_view()), name="product_delete"),
]
