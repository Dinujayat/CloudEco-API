import json
import os
import redis

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
CACHE_TTL_SECONDS = 300 # 5 minutes

redis_client = redis.Redis(
    host=REDIS_HOST, 
    port=REDIS_PORT, 
    decode_responses=True,
    socket_connect_timeout = 1, 
    socket_timeout = 1 # Set a timeout for Redis operations to prevent hanging if Redis is unavailable
)

def is_redis_available() -> bool:
    # checks if the Redis server is available by sending a ping command.
    return redis_client.ping()

def get_cached_prediction(cache_key: str):
    # retrieves the cached prediction result from Redis using the cache key. 
    # If the key is not found, it returns None.
    cached_data = redis_client.get(cache_key)
    if cached_data is None:
        return None
    return json.loads(cached_data)

def add_prediction_to_cache(cache_key: str, prediction: dict) -> None:
    # adds the prediction result to Redis cache with the specified cache key 
    # and sets an expiration time (TTL) for the cached data.
    redis_client.setex(
        cache_key, 
        CACHE_TTL_SECONDS, 
        json.dumps(prediction)
    )

