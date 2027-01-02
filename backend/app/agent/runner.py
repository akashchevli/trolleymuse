from google.genai import types

from app.llm.client import GeminiClient
from app.llm.tools import search_product_tool

from .executor import execute_tool
from .prompts import SYSTEM_PROMPT

TOOLS = [types.Tool(function_declarations=[search_product_tool])]

MAX_STEPS = 5


async def run_agent(client: GeminiClient, message: str) -> str:
    messages = [types.Content(role="user", parts=[types.Part(text=message)])]

    for _ in range(MAX_STEPS):
        response = await client.generate(
            messages=messages, system_instruction=SYSTEM_PROMPT, tools=TOOLS
        )

        if not response.function_calls:
            return response.text or "I couldn't generate a response."

        messages.append(response.candidates[0].content)

        function_responses = []

        for call in response.function_calls:
            result = await execute_tool(
                name=call.name,
                args=call.args or {},
            )

            function_responses.append(
                types.Part(
                    function_response=types.FunctionResponse(
                        id=call.id, name=call.name, response=result
                    )
                )
            )

        messages.append(types.Content(role="user", parts=function_responses))

    return "I couldn't complete your request. Please try again."
