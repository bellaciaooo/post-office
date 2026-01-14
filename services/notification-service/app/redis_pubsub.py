import redis
import os
import json

REDIS_HOST = os.getenv("REDIS_HOST", "redis")

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=6379,
    decode_responses=True
)

CHANNEL = "notifications"

def publish(message: dict):
    redis_client.publish(CHANNEL, json.dumps(message))
