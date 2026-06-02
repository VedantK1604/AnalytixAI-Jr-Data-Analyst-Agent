"""Main FastAPI application entry point for AnalytixAI."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from analytixai.core.config import settings
from analytixai.core.logging import logger, setup_logging
from analytixai.api.router import api_router
from analytixai.api.errors import validation_exception_handler, general_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi import Request

# Setup logging
setup_logging()

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Enterprise AI Data Analytics Agent Backend",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Middleware (important for future frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Exception handlers
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# Include API routers
app.include_router(api_router)

# Root health check
@app.get("/health", tags=["Health"])
async def root_health():
    """Root health check."""
    return {"status": "ok", "message": "AnalytixAI Backend is running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=settings.BACKEND_PORT, reload=True)
