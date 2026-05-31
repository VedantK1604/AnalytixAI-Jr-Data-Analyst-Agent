"""Main FastAPI application entry point for AnalytixAI Backend."""

from fastapi import FastAPI

app = FastAPI(
    title="AnalytixAI",
    description="Enterprise AI Data Analytics Agent",
    version="0.1.0",
)

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "analytixai-backend"}
