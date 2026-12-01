from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.interactions import router as interactions_router
from app.api.routes.medications import router as medications_router
from app.api.routes.root import router as root_router
from app.api.routes.stock_items import router as stock_items_router
from app.core.config import get_cors_origins

app = FastAPI(title="HomeFarm")

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type"],
)

app.include_router(root_router)
app.include_router(medications_router)
app.include_router(stock_items_router)
app.include_router(interactions_router)
