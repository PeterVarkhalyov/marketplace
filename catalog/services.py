from django.db.models import QuerySet

from catalog.models import Product


def get_products_by_category(category_id: int) -> QuerySet[Product]:
    """Вернуть товары указанной категории."""
    return Product.objects.filter(category_id=category_id).select_related("category").order_by("name", "price", "pk")
