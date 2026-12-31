from fastapi import FastAPI

from app.api.health import router as health_router

app = FastAPI(
    title="TrolleyMuse API",
    version="0.1.0",
    description="Backend for the TrolleyMuse conversational shopping assistant",
)

app.include_router(health_router, tags=["Health"])
