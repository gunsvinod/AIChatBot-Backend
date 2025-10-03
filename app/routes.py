from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.chatbot import process_query
from app.models import Product, FAQ
from app.schemas import ChatRequest, ProductCreate, FAQCreate
from app.utils import get_db

router = APIRouter()

@router.post("/chat")
async def chat_endpoint(request: ChatRequest):
    response = await process_query(request.query)
    return {"reply": response}

@router.post("/products")
def create_product(product: ProductCreate, db: Session = Depends(get_db)):

    db_product = Product(
        name=product.name,
        description=product.description,
        price=product.price,
        image=product.image,
    )
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return {"message": "Product created successfully", "product": db_product.__dict__}


@router.post("/faqs")
def create_product(faq: FAQCreate, db: Session = Depends(get_db)):

    db_faq = FAQ(
        question=faq.question,
        answer=faq.answer,
    )
    db.add(db_faq)
    db.commit()
    db.refresh(db_faq)
    return {"message": "FAQ created successfully", "product": db_faq.__dict__}

