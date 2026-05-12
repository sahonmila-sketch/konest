from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from api.routers import scan
from core.config import settings
from core.database import engine
from core.models import Base


@asynccontextmanager
async def lifespan(application: FastAPI):
    # Auto-create tables on startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Concert Ticket System API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS — Tashqi ulanishlarni ruxsat berish
# Netlify, Ngrok yoki boshqa domainlar uchun "*" ishlatamiz
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(scan.router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"status": "ok", "message": "Concert API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api.main:app", host=settings.API_HOST, port=settings.API_PORT, reload=settings.DEBUG)
