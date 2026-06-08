from fastapi import APIRouter, Depends
from core.schemas import HealthCheck
from services.llama import llm_service
from api.dependencies import get_api_key

router = APIRouter()

@router.get("", response_model=HealthCheck)
async def health_check(_: str = Depends(get_api_key)):
    return {
        "status": "healthy",
        "model_loaded": llm_service.model_loaded,
        "services": {
            "llm": "ready" if llm_service.model_loaded else "loading",
            "stt": "ready",
            "tts": "ready"
        }
    }
