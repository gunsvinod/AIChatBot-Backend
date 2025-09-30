from fastapi import FastAPI
from app.routes import router

app = FastAPI(title="E-commerce GenAI Chatbot")

from fastapi.middleware.cors import CORSMiddleware
from app.routes import router   # if you’re using router

app = FastAPI(title="E-commerce GenAI Chatbot")

# Allow frontend (React) to call backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],    
)

app.include_router(router)

@app.get("/")
def root():
    return {"message": "E-commerce GenAI Chatbot is running!"}
