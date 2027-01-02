import logging
from typing import Any

from pydantic import ValidationError

from app.db.session import session_factory
from app.llm.tools import search_product_tool
from app.schemas.product import ProductFilters, ProductResponse
from app.services.product import search_products

logger = logging.getLogger(__name__)


async def _search_products(args: dict[str, Any]) -> dict[str, Any]:
    """Validate the search filters and return one page of catalog results."""
    allowed_fields = search_product_tool.parameters.properties
    if args.keys() - allowed_fields.keys():
        return {"error": "Unsupported search filter."}

    try:
        filters = ProductFilters.model_validate(args)
    except ValidationError as exc:
        return {
            "error": "Invalid search filters.",
            "fields": [error["loc"][0] for error in exc.errors() if error["loc"]],
        }

    async with session_factory() as db:
        products = await search_products(db, filters)
        results = [
            ProductResponse.model_validate(product).model_dump(mode="json")
            for product in products
        ]

    return {"products": results, "returned_count": len(results)}


TOOL_REGISTRY = {search_product_tool.name: _search_products}


async def execute_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    """Run a registered tool and return its result to the agent."""
    handler = TOOL_REGISTRY.get(name)
    if handler is None:
        return {"error": "Unknown tool."}

    try:
        return await handler(args)
    except Exception:
        logger.exception("Tool execution failed for %s", name)
        return {"error": "Tool execution failed."}
