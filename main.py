"""
Main FastAPI application entry point.

This module creates and configures the FastAPI application with:
- API routes
- Database connection
- CORS middleware
- Error handling
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.api import api_router
from core.database import dispose_engine, init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.

    Handles startup and shutdown events.
    """
    # Startup: Initialize database
    print("Initializing database...")
    init_db(create_tables=True)
    print("Database initialized successfully")

    yield

    # Shutdown: Clean up database connections
    print("Disposing database connections...")
    dispose_engine()
    print("Shutdown complete")


# Create FastAPI application
app = FastAPI(
    title="Solar PPA Financial Platform API",
    description="Professional-grade REST API for solar PV project development and financial modeling",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router)


# Root endpoint
@app.get("/")
def root():
    """Root endpoint with API information."""
    return {
        "name": "Solar PPA Financial Platform API",
        "version": "1.0.0",
        "description": "Professional-grade REST API for solar PV project development",
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/api/health",
    }


# Run with: uvicorn main:app --reload
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
