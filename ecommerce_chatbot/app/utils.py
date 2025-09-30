import re
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from spellchecker import SpellChecker

spell = SpellChecker()  

# Load embedding model
embedder = SentenceTransformer("all-MiniLM-L6-v2")

# Example product catalog
PRODUCTS = [
    {"id": 1, "name": "Nike Air Zoom", "desc": "Lightweight running shoes", "price": 1999, "image": "/images/nike.jpg"},
    {"id": 2, "name": "Adidas Runner", "desc": "Comfortable running shoes", "price": 2499, "image": "/images/adidas.jpg"},
    {"id": 3, "name": "Puma Speed", "desc": "Affordable sports shoes", "price": 1799, "image": "/images/puma.jpg"},
    {"id": 4, "name": "Campus", "desc": "Maintainble sports shoes", "price": 3099, "image": "/images/puma.jpg"},
]

FAQS = [
    {"id": "faq1", "question": "What is your return policy?", "answer": "You can return items within 30 days of delivery."},
    {"id": "faq2", "question": "How long does delivery take?", "answer": "Standard delivery takes 3-5 business days."},
    {"id": "faq3", "question": "Do you offer free shipping?", "answer": "Yes, free shipping on orders above ₹2000."},
    {"id": "faq4", "question": "How can I track my order?", "answer": "Use the order tracking link sent to your email."},
]

ORDERS = {
    "1001": {"status": "Shipped", "items": ["Nike Air Zoom", "Adidas Runner"], "total": 4498},
    "1002": {"status": "Processing", "items": ["Puma Speed"], "total": 1799},
    "1003": {"status": "Delivered", "items": ["Campus"], "total": 3099},
}


# Build index
embeddings = embedder.encode([p["desc"] for p in PRODUCTS])
index = faiss.IndexFlatL2(embeddings.shape[1])
index.add(np.array(embeddings))

faq_embeddings = embedder.encode([faq["question"] for faq in FAQS])
faq_index = faiss.IndexFlatL2(faq_embeddings.shape[1])
faq_index.add(np.array(faq_embeddings))

def search_products(query: str, k=2):
    query_emb = embedder.encode([query])
    D, I = index.search(np.array(query_emb), k)  # top-k results
    results = [PRODUCTS[i] for i in I[0]]
    return results

# def search_faq(query: str, k=1):
#     query_emb = embedder.encode([query])
#     D, I = faq_index.search(np.array(query_emb), k)
#     best_match = FAQS[I[0][0]]
#     return best_match

def search_faq(query: str, k=1, threshold=0.6):
    query_emb = embedder.encode([query])
    D, I = faq_index.search(np.array(query_emb), k)
    
    # FAISS returns squared L2 distance (lower = better)
    best_idx = I[0][0]
    best_score = D[0][0]
    
    # Convert L2 distance into similarity (you can tweak this)
    similarity = 1 / (1 + best_score)  # rough normalization
    
    if similarity >= threshold:
        return FAQS[best_idx]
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


def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", "", text)
    text = " ".join(text.split())
    corrected = [spell.correction(w) or w for w in text.split()]
    return " ".join(corrected)


