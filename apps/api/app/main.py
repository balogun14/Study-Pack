from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.database import close_db, init_db


@asynccontextmanager
async def lifespan(_: FastAPI):
    if settings.is_development:
        await init_db()

    yield

    await close_db()


def create_app() -> FastAPI:
    app = FastAPI(
        title="StudyPack API",
        description="AI-Powered Collaborative Study & Peer-Graded Exam Platform",
        version="1.0.0",
        docs_url="/docs" if settings.is_development else None,
        redoc_url="/redoc" if settings.is_development else None,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    from app.api.v1.router import v1_router

    app.include_router(v1_router, prefix="/api/v1")

    @app.get("/")
    async def root():
        return {
            "name": "StudyPack API",
            "version": "1.0.0",
            "docs": "/docs",
            "status": "healthy",
        }

    @app.get("/health")
    async def health_check():
        return {"status": "healthy"}

    return app


app = create_app()


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.is_development,
        log_level=settings.LOG_LEVEL.lower(),
    )
