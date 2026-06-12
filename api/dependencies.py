"""Authentication dependencies for API endpoints."""

import logging

from fastapi import Header, HTTPException, status

from config import settings

logger = logging.getLogger(__name__)


async def get_api_key(x_api_key: str = Header(..., alias="X-API-Key")) -> str:
    """Validate API key from request header.

    Args:
        x_api_key: API key from X-API-Key header

    Returns:
        The API key if valid

    Raises:
        HTTPException: If API key is invalid
    """
    if x_api_key != settings.API_KEY_SECRET:
        logger.warning(f"Invalid API key attempt: {x_api_key[:10]}...***")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API Key"
        )
    return x_api_key
