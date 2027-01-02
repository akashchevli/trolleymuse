from google.genai import types

search_product_tool = types.FunctionDeclaration(
    name="search_products",
    description=(
        "Search the product catalog using customer preferences, "
        "price range, category and availability."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "category": types.Schema(
                type=types.Type.STRING,
                description="Product category slug, such as headphones or laptops.",
            ),
            "max_price": types.Schema(
                type=types.Type.NUMBER,
                description="Maximum product price in INR.",
            ),
            "wireless": types.Schema(
                type=types.Type.BOOLEAN,
                description="Whether the product should be wireless.",
            ),
            "in_stock": types.Schema(
                type=types.Type.BOOLEAN,
                description="Whether the product must be available in stock.",
            ),
        },
    ),
)
