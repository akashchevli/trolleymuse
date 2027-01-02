import asyncio

from google import genai
from google.genai import types

from app.core.config import settings
from app.db.session import engine, session_factory
from app.llm.tools import search_product_tool
from app.schemas.product import ProductFilters, ProductResponse
from app.services.product import search_products


async def run_demo():
    async with genai.Client(
        api_key=settings.gemini_api_key.get_secret_value()
    ).aio as client:
        user_message = "I am looking for wireless headphones under ₹5000."
        response = await client.models.generate_content(
            model=settings.gemini_model,
            contents=user_message,
            config=types.GenerateContentConfig(
                system_instruction=(
                    "You are TrolleyMuse, an e-commerce shopping assistant. "
                    "Use the available tools to retrieve product information. "
                    "Never invent product names, prices or availability."
                ),
                tools=[types.Tool(function_declarations=[search_product_tool])],
                automatic_function_calling=types.AutomaticFunctionCallingConfig(
                    disable=True
                ),
            ),
        )

        function_calls = response.function_calls

        if not function_calls:
            print(response.text)
            return

        function_response = []
        for function_call in function_calls:
            print("Tool name:", function_call.name)
            print("Arguments:", function_call.args)

            if function_call.name == "search_products":
                filters = ProductFilters.model_validate(function_call.args or {})

                async with session_factory() as db:
                    products = await search_products(db, filters)

                    results = [
                        ProductResponse.model_validate(product).model_dump(mode="json")
                        for product in products
                    ]

                function_response.append(
                    types.Part(
                        function_response=types.FunctionResponse(
                            id=function_call.id,
                            name=function_call.name,
                            response={
                                "products": results,
                                "returned_count": len(results),
                            },
                        )
                    )
                )

        if not function_response:
            return

        print("Function Response:", function_response)

        messages = [
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=user_message)],
            ),
            response.candidates[0].content,
            types.Content(
                role="user",
                parts=function_response,
            ),
        ]

        print("Messages:", messages)

        final_response = await client.models.generate_content(
            model=settings.gemini_model,
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=(
                    "You are TrolleyMuse, an e-commerce shopping assistant. "
                    "Recommend products using only the supplied catalog results. "
                    "Do not recommend out-of-stock products. "
                    "Respect the customer's budget strictly. "
                    "Include product names, prices and relevant features. "
                    "Keep your response concise."
                ),
            ),
        )

        print(final_response.text)
        print(final_response.usage_metadata)


async def main():
    try:
        await run_demo()
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
