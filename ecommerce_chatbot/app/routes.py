from fastapi import APIRouter
from pydantic import BaseModel
from app.chatbot import process_query

router = APIRouter()

class ChatRequest(BaseModel):
    query: str

@router.post("/chat")
async def chat_endpoint(request: ChatRequest):
    response = await process_query(request.query)
    return {"reply": response}

# text clraing
# entity extraction

