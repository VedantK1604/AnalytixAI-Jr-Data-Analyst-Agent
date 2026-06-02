"""Custom error handlers for FastAPI."""

from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from analytixai.schemas.base import ErrorResponse, ErrorDetail
from analytixai.core.logging import logger


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors."""
    logger.warning("Validation error", extra={"errors": exc.errors()})
    error = ErrorDetail(
        code="VALIDATION_ERROR",
        message="Input validation failed",
        details={"errors": exc.errors()}
    )
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=ErrorResponse(error=error).model_dump()
    )


async def general_exception_handler(request: Request, exc: Exception):
    """Catch all other exceptions."""
    logger.error("Unhandled exception", exc_info=True, extra={"path": request.url.path})
    error = ErrorDetail(
        code="INTERNAL_SERVER_ERROR",
        message="An unexpected error occurred"
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse(error=error).model_dump()
    )
