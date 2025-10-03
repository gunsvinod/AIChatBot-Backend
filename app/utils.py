import re
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from spellchecker import SpellChecker
from app.database import SessionLocal
from app.models import Product, FAQ, Order
from app.database import engine
from app.models import Base

print("Creating tables in Postgres...")
Base.metadata.create_all(bind=engine)
print("Done.")


spell = SpellChecker()

# Load embedding model
embedder = SentenceTransformer("all-MiniLM-L6-v2")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

ORDERS = {
    "1001": {"status": "Shipped", "items": ["Nike Air Zoom", "Adidas Runner"], "total": 4498},
    "1002": {"status": "Processing", "items": ["Puma Speed"], "total": 1799},
    "1003": {"status": "Delivered", "items": ["Campus"], "total": 3099},
}


def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", "", text)
    text = " ".join(text.split())
    corrected = [spell.correction(w) or w for w in text.split()]
    return " ".join(corrected)

# Search products (fetch descriptions, then use FAISS embedding)
def search_products(query: str, k=2):
    db = SessionLocal()
    products = db.query(Product).all()
    db.close()
    
    # Build FAISS index dynamically
    descriptions = [p.description for p in products]
    embeddings = embedder.encode(descriptions)
    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(np.array(embeddings))

    query_emb = embedder.encode([query])
    D, I = index.search(np.array(query_emb), k)
    results = [products[i].__dict__ for i in I[0]]
    return results

def search_faq(query: str, k=1, threshold=0.6):
    db = SessionLocal()
    faqs = db.query(FAQ).all()
    db.close()

    questions = [f.question for f in faqs]
    faq_embeddings = embedder.encode(questions)
    index = faiss.IndexFlatL2(faq_embeddings.shape[1])
    index.add(np.array(faq_embeddings))

    query_emb = embedder.encode([query])
    D, I = index.search(np.array(query_emb), k)
    best_idx = I[0][0]
    best_score = D[0][0]
    similarity = 1 / (1 + best_score)

    if similarity >= threshold:
        return faqs[best_idx].__dict__
    else:
        return None
    
def get_order_status(order_id: str):
    if order_id in ORDERS:
        order = ORDERS[order_id]
        return {
            "type": "text",
            "content": f"Order {order_id} is {order['status']}. Items: {', '.join(order['items'])}. Total: ₹{order['total']}."
        }
    else:
        return {"type": "text", "content": f"Order {order_id} not found."}


# def get_order_status(order_id: str):
#     db = SessionLocal()
#     order = db.query(Order).filter(Order.id == order_id).first()
#     db.close()

#     if order:
#         return {
#             "type": "text",
#             "content": f"Order {order.id} is {order.status}. Total: ₹{order.total}."
#         }
#     else:
#         return {"type": "text", "content": f"Order {order_id} not found."}
    
