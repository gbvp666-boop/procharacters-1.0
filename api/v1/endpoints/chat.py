from fastapi import APIRouter, Depends, UploadFile, File, Form, Body
from typing import Optional, Union
from core.schemas import ChatRequest, ChatResponse
from services.chat import process_chat
from api.dependencies import get_api_key

router = APIRouter()

@router.post("", response_model=ChatResponse)
async def chat_endpoint(
    request: Optional[ChatRequest] = Body(None),
    text: Optional[str] = Form(None),
    audio: Optional[UploadFile] = File(None),
    return_audio: Optional[bool] = Form(False),
    api_key: str = Depends(get_api_key)
):
    # Handle form-data if no JSON body is provided
    if request is None:
        request = ChatRequest(
            text=text,
            return_audio=return_audio
        )
    
    return await process_chat(request, audio)
