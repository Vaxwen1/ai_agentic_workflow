import json
from typing import List, Optional
from fastapi import APIRouter, Form, File, UploadFile, status
from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel
from agents.deep_agent import ask_ai_agent, create_chat_title
from file_handler import decode_file

router = APIRouter()

class ModelResponse(BaseModel):
    threadId: str
    chatTitle: Optional[str]
    content: str
    inputTokens: int
    outputTokens: int
    totalTokens: int

@router.post("/", response_model=ModelResponse, status_code=status.HTTP_200_OK, response_model_exclude_none=True)
async def handle_event(
    threadId: str = Form(...),
    content: str = Form(...),
    username: str = Form(...),
    isFirstPrompt: bool = Form(...),
    files: List[UploadFile] = File([])
) -> ModelResponse:
    print(f"Received request for thread: {threadId}, prompt: {content} from user {username}")
    
    user_request = f"User question: {content}"

    if files:
        file_context = await decode_file(files)
        user_request += f"\n\nUser attached the following context:\n{file_context}"
    
    llm_response = ask_ai_agent(user_request, threadId)
    usage = llm_response.get("usage_metadata", {})

    if(isFirstPrompt):
        conversation = [
            ("human", content),
            ("ai", llm_response["response"])
        ]
        chatTitle = create_chat_title(conversation)
    else:
        chatTitle = None


    print(chatTitle);
    
    response = ModelResponse(
        threadId=threadId,
        chatTitle=chatTitle,
        content=llm_response.get("response", ""),
        inputTokens=usage.get("input_tokens", 0),
        outputTokens=usage.get("output_tokens", 0),
        totalTokens=usage.get("total_tokens", 0),
    )

   

    return response