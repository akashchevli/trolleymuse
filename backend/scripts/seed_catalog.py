import asyncio
import json
from decimal import Decimal
from pathlib import Path

from sqlalchemy import select, text

from app.db.session import engine, session_factory
from app.models import Category, Product

DATA = Path(__file__).resolve().parents[1] / "data"


async def seed_catalog() -> None:
    categories = json.loads((DATA / "categories.json").read_text(encoding="utf-8"))
    products = json.loads((DATA / "products.json").read_text(encoding="utf-8"))

    if len({p["name"] for p in products}) != len(products):
        raise ValueError("Sample product names must be unique")

    async with session_factory.begin() as session:
        # Serialize concurrent seed runs since the catalog has no unique SKU.
        await session.execute(text("SELECT pg_advisory_xact_lock(740215)"))
        by_slug = {c.slug: c for c in await session.scalars(select(Category))}
        added_categories = 0
        for row in categories:
            if row["slug"] not in by_slug:
                category = Category(**row)
                session.add(category)
                by_slug[category.slug] = category
                added_categories += 1

        await session.flush()

        # Match by category and name. Leave existing prices and inventory alone.
        names = [p["name"] for p in products]
        query = select(Product.category_id, Product.name).where(Product.name.in_(names))
        existing = set(await session.execute(query))
        added_products = 0
        for item in products:
            fields = item.copy()
            category_id = by_slug[fields.pop("category_slug")].id
            if (category_id, fields["name"]) in existing:
                continue

            fields["price"] = Decimal(fields["price"])
            if fields["rating"] is not None:
                fields["rating"] = Decimal(fields["rating"])
            session.add(Product(category_id=category_id, **fields))
            added_products += 1

    print(f"Added {added_categories} categories and {added_products} products.")


async def main() -> None:
    try:
        await seed_catalog()
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
