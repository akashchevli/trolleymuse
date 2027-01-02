from fastapi import FastAPI

from app.api.health import router as health_router
from app.api.products import router as products_router

app = FastAPI(
    title="TrolleyMuse API",
    version="0.1.0",
    description="Backend for the TrolleyMuse conversational shopping assistant",
)

app.include_router(health_router, tags=["Health"])
app.include_router(products_router)
