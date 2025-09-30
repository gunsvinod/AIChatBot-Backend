import redis

# Connect to Redis running in Docker
# If you mapped port 6379 in docker run -p 6379:6379 redis, use localhost
r = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)

def view_cache():
    keys = r.keys("*")
    if not keys:
        print("No cache entries found.")
        return
    
    print(f"Found {len(keys)} cached queries:\n")
    for key in keys:
        value = r.get(key)
        ttl = r.ttl(key)
        print(f"Query: {key}")
        print(f"Answer: {value[:100]}...")  # show first 100 chars
        print(f"TTL: {ttl} seconds\n")

if __name__ == "__main__":
    view_cache()
