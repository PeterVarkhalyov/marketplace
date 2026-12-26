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


def get_cached_products(queryset: QuerySet[Product], *, category_id: int | None = None) -> list[Product]:
    """Загрузить товары страницы, уже отфильтрованной по видимости."""
    queryset = queryset.select_related("category")
    revisions: list[tuple[object, ...]] = list(
        queryset.values_list(
            "pk", "updated_at", "name", "price", "image", "owner_id", "is_published", "category_id", "category__name"
        )
    )
    if category_id is None:
        if not revisions:
            return []
        fingerprint = sha256(repr(revisions).encode()).hexdigest()
        cache_key = f"catalog:product-list:{queryset.db}:{fingerprint}"
        source = queryset
    else:
        cache_key = f"category_{category_id}"
        source = get_products_by_category(category_id).using(queryset.db)

    try:
        cached_products: list[Product] | None = cache.get(cache_key)
    except RedisError:
        return list(queryset)
    if cached_products is not None:
        page_products = _matching_page(cached_products, revisions)
        if page_products is not None:
            return page_products

    products = list(source)
    page_products = _matching_page(products, revisions)
    if page_products is None:
        # Товары могли измениться между чтением состава страницы и загрузкой данных.
        return products if category_id is None else list(queryset)
    with suppress(RedisError):
        cache.set(cache_key, products, timeout=PRODUCT_LIST_CACHE_TIMEOUT)
    return page_products


def _matching_page(products: list[Product], revisions: list[tuple[object, ...]]) -> list[Product] | None:
    products_by_id: dict[object, Product] = {product.pk: product for product in products}
    page_products = [products_by_id[revision[0]] for revision in revisions if revision[0] in products_by_id]
    page_revisions = [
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
        for product in page_products
    ]
    return page_products if page_revisions == revisions else None
