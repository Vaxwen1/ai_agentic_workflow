import json
import uuid
from typing import List, Optional
from fastapi import APIRouter, File, UploadFile, status
from pydantic import BaseModel
from agents.deep_agent import ask_ai_agent, create_chat_title
from file_handler import decode_file

router = APIRouter()


class ChatInfo(BaseModel):
    threadId: str
    title: Optional[str] = None


class MessageResponse(BaseModel):
    content: str
    input_tokens: int
    output_tokens: int
    total_tokens: int


class StartChatResponse(BaseModel):
    chat: ChatInfo
    message: MessageResponse


async def run_agent(thread_id: str, data: UploadFile, files: List[UploadFile]):
    payload = json.loads(await data.read())
    content = payload.get("content", "")

    print(f"Received request for thread: {thread_id}, prompt: {content}")

    user_request = f"User question: {content}"

    if files:
        file_context = await decode_file(files)
        if file_context:
            user_request += f"\n\nUser attached the following context:\n{file_context}"

    llm_response = ask_ai_agent(user_request, thread_id)
    usage = llm_response.get("usage_metadata") or {}

    message = MessageResponse(
        content=llm_response.get("response", ""),
        input_tokens=usage.get("input_tokens", 0),
        output_tokens=usage.get("output_tokens", 0),
        total_tokens=usage.get("total_tokens", 0),
    )

    return content, message


@router.post("/startChat", response_model=StartChatResponse, status_code=status.HTTP_200_OK)
async def start_chat(
    data: UploadFile = File(...),
    files: List[UploadFile] = File([])
) -> StartChatResponse:
    thread_id = str(uuid.uuid4())
    content, message = await run_agent(thread_id, data, files)

    title = create_chat_title([
        ("human", content),
        ("ai", message.content)
    ])

    return StartChatResponse(
        chat=ChatInfo(threadId=thread_id, title=title),
        message=message,
    )


@router.post("/{threadId}/message", response_model=MessageResponse, status_code=status.HTTP_200_OK)
async def send_message(
    threadId: str,
    data: UploadFile = File(...),
    files: List[UploadFile] = File([])
) -> MessageResponse:
    _, message = await run_agent(threadId, data, files)
    return message


@router.get("/list", response_model=List[ChatInfo], status_code=status.HTTP_200_OK)
async def list_chats() -> List[ChatInfo]:
    return []
