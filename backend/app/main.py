"""
CharityChain AI – FastAPI Backend Entry Point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import uvicorn
import os

from app.database import engine, Base
from app.api import (
    auth,
    donations,
    ngos,
    admin,
    matching,
    notifications,
    blockchain,
    analytics,
    emergency,
    websocket_routes,
)
from app.utils.config import settings

# ─── Rate Limiter ────────────────────────────────────────────────────────────
limiter = Limiter(key_func=get_remote_address)

# ─── App Initialization ───────────────────────────────────────────────────────
app = FastAPI(
    title="CharityChain AI API",
    description="Smart Multi-Resource Donation Platform powered by AI & Blockchain",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# ─── CORS ─────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Static Files (Proof Images) ──────────────────────────────────────────────
os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# ─── Database Init ────────────────────────────────────────────────────────────
@app.on_event("startup")
async def startup():
    Base.metadata.create_all(bind=engine)

# ─── Routers ──────────────────────────────────────────────────────────────────
app.include_router(auth.router,            prefix="/api/auth",           tags=["Authentication"])
app.include_router(donations.router,       prefix="/api/donations",      tags=["Donations"])
app.include_router(ngos.router,            prefix="/api/ngos",           tags=["NGOs"])
app.include_router(admin.router,           prefix="/api/admin",          tags=["Admin"])
app.include_router(matching.router,        prefix="/api/matching",       tags=["AI Matching"])
app.include_router(notifications.router,   prefix="/api/notifications",  tags=["Notifications"])
app.include_router(blockchain.router,      prefix="/api/blockchain",     tags=["Blockchain"])
app.include_router(analytics.router,       prefix="/api/analytics",      tags=["Analytics"])
app.include_router(emergency.router,       prefix="/api/emergency",      tags=["Emergency"])
app.include_router(websocket_routes.router,prefix="/ws",                 tags=["WebSocket"])

# ─── Health Check ─────────────────────────────────────────────────────────────
@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "service": "CharityChain AI API", "version": "1.0.0"}


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
