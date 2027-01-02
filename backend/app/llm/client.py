from google import genai
from google.genai import types

from app.core.config import settings


class GeminiClient:
    """Handles asynchronous requests to Gemini."""

    def __init__(self):
        self.model = settings.gemini_model
        self.client = genai.Client(
            api_key=settings.gemini_api_key.get_secret_value()
        ).aio

    async def generate(
        self,
        messages: list[types.Content],
        system_instruction: str,
        tools: list[types.Tool] | None = None,
    ) -> types.GenerateContentResponse:
        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            tools=tools,
            automatic_function_calling=types.AutomaticFunctionCallingConfig(
                disable=True
            ),
        )

        return await self.client.models.generate_content(
            model=self.model, contents=messages, config=config
        )

    async def close(self) -> None:
        await self.client.aclose()
