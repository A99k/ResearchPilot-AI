"""
File: backend/main.py
"""

import os
from contextlib import asynccontextmanager

from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from core.rate_limiter import limiter

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.auth import router as auth_router
from api.compare import router as compare_router
from api.health import router as health_router
from api.notes import router as notes_router
from api.query import router as query_router
from api.summarize import router as summarize_router
from api.upload import router as upload_router
from api.users import router as users_router

from core.config import settings
from core.logger import logger

from middleware.csrf import CSRFMiddleware


# =============================================================================
# Application Lifecycle
# =============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application startup and shutdown events.
    """

    logger.info("=" * 60)
    logger.info("Starting MultiModal RAG Research Assistant...")
    logger.info("=" * 60)

    logger.info(f"Gemini Model      : {settings.GEMINI_MODEL}")
    logger.info(f"Embedding Model   : {settings.EMBEDDING_MODEL}")
    logger.info(f"Vector DB         : {settings.CHROMA_DB_PATH}")
    logger.info(f"Chunk Size        : {settings.CHUNK_SIZE}")
    logger.info(f"Chunk Overlap     : {settings.CHUNK_OVERLAP}")
    logger.info(f"Top-K Retrieval   : {settings.TOP_K}")

    logger.info("Backend started successfully.")

    yield

    logger.info("=" * 60)
    logger.info("Stopping Backend...")
    logger.info("=" * 60)


# =============================================================================
# FastAPI Application
# =============================================================================

app = FastAPI(
    title="MultiModal RAG Research Assistant",
    description="""
A portfolio-quality Retrieval Augmented Generation (RAG) application
built using FastAPI, LangChain, ChromaDB and Gemini.

Features
---------
• PDF Processing
• Image OCR
• Semantic Search
• Research Paper Summarization
• Paper Comparison
• Study Notes Generation
• Source Citations
""",
    version="1.0.0",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler,
)

# =============================================================================
# CORS
# =============================================================================

app.add_middleware(CSRFMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.FRONTEND_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =============================================================================
# Register Routers
# =============================================================================

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(health_router)
app.include_router(upload_router)
app.include_router(query_router)
app.include_router(summarize_router)
app.include_router(compare_router)
app.include_router(notes_router)


# =============================================================================
# Root Endpoint
# =============================================================================

@app.get(
    "/",
    tags=["Root"],
)
async def root():
    """
    Root Endpoint.
    """

    return {
        "application": "MultiModal RAG Research Assistant",
        "version": "1.0.0",
        "status": "Running",
        "docs": "/docs",
        "redoc": "/redoc",
    }


# =============================================================================
# API Information
# =============================================================================

@app.get(
    "/api",
    tags=["Root"],
)
async def api_information():
    """
    API Information.
    """

    return {
        "upload": "/upload",
        "query": "/query",
        "summarize": "/summarize",
        "compare": "/compare",
        "notes": "/notes",
        "health": "/health",
    }


# =============================================================================
# Local / Production Server
# =============================================================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", 8000)),
        reload=False,
        log_level="info",
    )
