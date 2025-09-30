# Mock DB logic (can replace with DynamoDB or SQLAlchemy)
products = [
    {"id": 1, "name": "Running Shoes", "price": 1500},
    {"id": 2, "name": "Sports Shoes", "price": 2500},
    {"id": 3, "name": "Casual Shirt", "price": 1200},
]

orders = {
    "1234": "Shipped - expected delivery 2 days",
    "5678": "Processing - will ship tomorrow",
}

def get_product_by_query(query: str):
    results = [p for p in products if any(word in p["name"].lower() for word in query.lower().split())]
    return results if results else "No matching products found."

def get_order_status(order_id: str):
    return orders.get(order_id, "Order not found.")
