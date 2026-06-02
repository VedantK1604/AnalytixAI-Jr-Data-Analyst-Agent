"""API dependencies for user context and common utilities."""

from fastapi import Depends, Header, HTTPException, status
from typing import Optional
from analytixai.schemas.user import CurrentUser
from analytixai.core.logging import logger


async def get_current_user(
    x_user_id: Optional[str] = Header(None, alias="X-User-ID"),
    x_email: Optional[str] = Header(None, alias="X-Email"),
) -> CurrentUser:
    """
    Extract current user from headers (for local development).
    In production, this will validate JWT / Cognito token.
    """
    if not x_user_id:
        # Mock user for development
        user = CurrentUser(
            user_id="local-user-001",
            email="vedant@example.com",
            tenant_id="default"
        )
        logger.debug("Using mock user for local development", extra={"user_id": user.user_id})
        return user

    user = CurrentUser(
        user_id=x_user_id,
        email=x_email
    )
    return user


# Common dependency for logging context
async def get_user_context(current_user: CurrentUser = Depends(get_current_user)):
    """Add user context to structlog."""
    logger.bind(user_id=current_user.user_id, tenant_id=current_user.tenant_id)
    return current_user
