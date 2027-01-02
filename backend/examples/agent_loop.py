import asyncio

from app.agent.runner import run_agent
from app.db.session import engine
from app.llm.client import GeminiClient


async def main() -> None:
    message = input("You: ").strip()
    if not message:
        return

    client = GeminiClient()
    try:
        answer = await run_agent(client, message)
        print(f"TrolleyMuse: {answer}")
    finally:
        await client.close()
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
