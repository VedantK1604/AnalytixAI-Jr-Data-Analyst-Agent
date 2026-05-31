"""Main FastAPI application entry point for AnalytixAI."""

from fastapi import FastAPI
from analytixai.core.config import settings
from analytixai.core.logging import logger, setup_logging

# Setup logging at startup
setup_logging()

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Enterprise AI Data Analytics Agent",
    version="0.1.0",
)

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    logger.info("Health check endpoint called", extra={
        "environment": settings.ENVIRONMENT,
        "port": settings.BACKEND_PORT
    })
    return {
        "status": "healthy", 
        "service": "analytixai-backend",
        "environment": settings.ENVIRONMENT
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=settings.BACKEND_PORT, reload=True)
