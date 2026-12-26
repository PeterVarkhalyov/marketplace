from contextlib import suppress
from hashlib import sha256

from django.core.cache import cache
from django.db.models import QuerySet
from redis.exceptions import RedisError

from catalog.models import Product

PRODUCT_LIST_CACHE_TIMEOUT = 300


def get_products_by_category(category_id: int) -> QuerySet[Product]:
    """Вернуть товары указанной категории."""
    return Product.objects.filter(category_id=category_id).select_related("category").order_by("name", "price", "pk")


def get_cached_products(queryset: QuerySet[Product]) -> list[Product]:
    """Загрузить товары страницы, уже отфильтрованной по видимости."""
    queryset = queryset.select_related("category")
    revisions = list(
        queryset.values_list(
            "pk", "updated_at", "name", "price", "image", "owner_id", "is_published", "category_id", "category__name"
        )
    )
    if not revisions:
        return []

    fingerprint = sha256(repr(revisions).encode()).hexdigest()
    cache_key = f"catalog:product-list:{queryset.db}:{fingerprint}"
    try:
        cached_products: list[Product] | None = cache.get(cache_key)
    except RedisError:
        return list(queryset)
    if cached_products is not None:
        return cached_products

    products = list(queryset)
    loaded_revisions = [
        (
            product.pk,
            product.updated_at,
            product.name,
            product.price,
            product.image.name,
            product.owner_id,
            product.is_published,
            product.category_id,
            product.category.name if product.category else None,
        )
        for product in products
    ]
    # Товары могли измениться между двумя запросами.
    if loaded_revisions == revisions:
        with suppress(RedisError):
            cache.set(cache_key, products, timeout=PRODUCT_LIST_CACHE_TIMEOUT)
    return products
