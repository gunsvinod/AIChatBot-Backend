📦 E-Commerce Chatbot Backend (FastAPI + Redis + Gemma3)

This is the backend service for the AI-powered E-commerce Chatbot.
It uses FastAPI, Redis, and a local LLM model (Gemma3-QAT) running via Docker Model Runner.
The chatbot supports:

🔎 Product search (via FAISS / keyword)

❓ FAQ answers

📦 Order status lookup

💬 Fallback to Gemma3-QAT LLM (local, no OpenAI cost)

⚡ Redis caching to avoid repeated expensive calls

🚀 Features

Hybrid pipeline:

Orders → direct DB lookup

Products → FAISS / keyword search

FAQs → local DB search

Else → fallback to Gemma3-QAT model

Redis cache: answers stored for 24h to reduce repeated model calls

OpenAI-compatible API: uses OpenAI SDK pointing to local Docker model runner

Modular design: easy to extend with RAG, vector DBs, or more models