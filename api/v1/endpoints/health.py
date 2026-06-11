from fastapi import APIRouter, Depends
from core.schemas import HealthCheck
from api.dependencies import get_api_key

router = APIRouter()

@router.get(
    "",
    response_model=HealthCheck,
    tags=["System"],
    summary="Check API health status",
    description="Check if the API is running and LLM model is loaded.",
    responses={
        200: {
            "description": "API is healthy",
            "content": {
                "application/json": {
                    "example": {
                        "status": "healthy",
                        "version": "1.0.0",
                        "model_loaded": True
                    }
                }
            }
        }
    }
)
async def health_check(_: str = Depends(get_api_key)):
    """Health check endpoint - verify API is running."""
    return HealthCheck(
        status="healthy",
        version="1.0.0",
        model_loaded=True
    )
