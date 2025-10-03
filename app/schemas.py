from pydantic import BaseModel

class ChatRequest(BaseModel):
    query: str

class ProductCreate(BaseModel):
    name: str
    description: str
    price: float
    image: str | None = None

class FAQCreate(BaseModel):
    question: str
    answer: str

