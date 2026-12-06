from fastapi import APIRouter

import endpoint
import chat_endpoint


router = APIRouter()

router.include_router(endpoint.router, prefix="/askLLM", tags=["askLLM"])
router.include_router(chat_endpoint.router, prefix="/chat", tags=["chat"])