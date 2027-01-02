from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ProductFilters(BaseModel):
    """Filter by category slug, inclusive price range and availability."""

    search: str | None = Field(default=None, max_length=150)
    category: str | None = Field(default=None, max_length=100)
    brand: str | None = Field(default=None, max_length=100)

    min_price: Decimal | None = Field(default=None, ge=0)
    max_price: Decimal | None = Field(default=None, ge=0)

    min_rating: Decimal | None = Field(default=None, ge=0, le=5)

    in_stock: bool | None = None

    wireless: bool | None = None
    noise_cancellation: bool | None = None
    min_battery_hours: int | None = Field(default=None, ge=0)
    min_ram_gb: int | None = Field(default=None, ge=0)
    min_storage_gb: int | None = Field(default=None, ge=0)
    mechanical: bool | None = None
    backlight: bool | None = None
    gps: bool | None = None

    sort_by: Literal["price", "rating", "name"] = "name"
    sort_order: Literal["asc", "desc"] = "asc"

    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=10, ge=1, le=50)

    @model_validator(mode="after")
    def validate_price_range(self):
        if (
            self.min_price is not None
            and self.max_price is not None
            and self.min_price > self.max_price
        ):
            raise ValueError("Minimum price cannot exceed maximum price")

        return self


class CategoryResponse(BaseModel):
    id: int
    name: str
    slug: str

    model_config = ConfigDict(from_attributes=True)


class ProductResponse(BaseModel):
    id: int
    name: str
    description: str | None
    brand: str | None
    price: Decimal
    currency: str
    rating: Decimal | None
    stock_quantity: int
    attributes: dict[str, Any]
    category: CategoryResponse

    model_config = ConfigDict(from_attributes=True)
