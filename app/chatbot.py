import redis
from openai import OpenAI
from app.utils import get_order_status, search_products, search_faq, clean_text

client = OpenAI(api_key="dummy",
    base_url="http://localhost:12434/engines/v1"
    )

redis_client = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)

async def process_query(query: str):

    cleaned_query = clean_text(query)
    print("CLEANED QUERY:", cleaned_query)

    if "order" in query.lower():
        order_id = "".join([c for c in query if c.isdigit()])
        if order_id:
            return get_order_status(order_id)

    if "shoe" in query.lower():
        products = search_products(cleaned_query)
        return {"type": "products", "items": products}
    
    # 3. FAQ handling
    faq = search_faq(cleaned_query)
    if faq:
        return {"type": "text", "content": faq["answer"]}
    
    # 4. Check Redis cache before GPT
    cached_answer = redis_client.get(cleaned_query)
    if cached_answer:
        print("CACHE HIT")
        return {"type": "text", "content": cached_answer}

    try:
        # resp = client.responses.create(
        #     model="ai/gemma3-",
        #     input=[
        #         {"role": "system", "content": "You are a helpful e-commerce assistant."},
        #         {"role": "user", "content": query},
        #     ],
        #     max_output_tokens=500,
        # )
        resp = client.chat.completions.create(
        model="ai/gemma3-qat:270M-F16",
        messages=[
            {"role": "system", "content": "You are a helpful e-commerce assistant."},
            {"role": "user", "content": query}
        ],
        max_tokens=300,
        user="user_id"
    )
        answer= resp.choices[0].message.content or "[Empty GPT-5 response]"

        # Save answer in Redis with TTL (e.g., 24h = 86400 sec)
        redis_client.setex(cleaned_query, 86400, answer)

        return {"type": "text", "content": answer}
    
    except Exception as e:
        return {"type": "text", "content": f"[Error calling GPT-5] {str(e)}"}