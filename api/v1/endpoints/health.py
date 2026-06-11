from fastapi import APIRouter, Depends
from core.schemas import HealthCheck
from api.dependencies import get_api_key

router = APIRouter()

@router.get("", response_model=HealthCheck)
async def health_check(_: str = Depends(get_api_key)):
    """Health check endpoint - verify API is running."""
    return HealthCheck(
        status="healthy",
        version="1.0.0",
        model_loaded=True
    )
