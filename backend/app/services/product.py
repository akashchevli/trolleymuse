from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models import Category, Product
from app.schemas.product import ProductFilters


async def search_products(db: AsyncSession, filters: ProductFilters) -> list[Product]:
    """Return one page of active products with their categories."""
    stmt = (
        select(Product)
        .options(joinedload(Product.category))
        .where(Product.is_active.is_(True))
    )

    if filters.search:
        stmt = stmt.where(
            or_(
                Product.name.icontains(filters.search, autoescape=True),
                Product.description.icontains(filters.search, autoescape=True),
            )
        )

    if filters.category:
        stmt = stmt.where(Product.category.has(Category.slug == filters.category))

    if filters.brand:
        stmt = stmt.where(Product.brand.ilike(filters.brand))

    if filters.min_price is not None:
        stmt = stmt.where(Product.price >= filters.min_price)

    if filters.max_price is not None:
        stmt = stmt.where(Product.price <= filters.max_price)

    if filters.min_rating is not None:
        stmt = stmt.where(Product.rating >= filters.min_rating)

    if filters.in_stock is not None:
        if filters.in_stock:
            stmt = stmt.where(Product.stock_quantity > 0)
        else:
            stmt = stmt.where(Product.stock_quantity == 0)

    boolean_attributes = {
        "wireless": filters.wireless,
        "noise_cancellation": filters.noise_cancellation,
        "mechanical": filters.mechanical,
        "backlight": filters.backlight,
        "gps": filters.gps,
    }
    for key, value in boolean_attributes.items():
        if value is not None:
            stmt = stmt.where(Product.attributes.contains({key: value}))

    numeric_attributes = {
        "battery_hours": filters.min_battery_hours,
        "ram_gb": filters.min_ram_gb,
        "storage_gb": filters.min_storage_gb,
    }
    for key, minimum in numeric_attributes.items():
        if minimum is not None:
            stmt = stmt.where(Product.attributes[key].as_integer() >= minimum)

    sort_columns = {
        "price": Product.price,
        "rating": Product.rating,
        "name": Product.name,
    }

    sort_column = sort_columns[filters.sort_by]

    if filters.sort_order == "desc":
        ordering = sort_column.desc()
    else:
        ordering = sort_column.asc()

    stmt = stmt.order_by(
        ordering.nulls_last(),
        Product.id.asc(),
    )

    offset = (filters.page - 1) * filters.page_size

    stmt = stmt.offset(offset).limit(filters.page_size)

    result = await db.scalars(stmt)

    return list(result.all())
