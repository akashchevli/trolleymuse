from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.product import ProductFilters, ProductResponse
from app.services.product import search_products

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("", response_model=list[ProductResponse])
async def get_products(
    filters: Annotated[ProductFilters, Query()],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    return await search_products(db, filters)
