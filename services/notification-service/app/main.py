from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from app.security import verify_jwt
import redis.asyncio as redis
import os
import asyncio
import json

app = FastAPI(title="Notification Service")

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
CHANNEL = "notifications"

@app.websocket("/ws/")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()  
    token = ws.query_params.get("token")

    if not token:
        await ws.close(code=1008)  # Policy Violation
        return

    payload = verify_jwt(token)
    if not payload:
        await ws.close(code=1008)
        return

    user_id = payload.get("sub")
    print(f"WebSocket connected for user {user_id}")

    redis_client = redis.Redis(host=REDIS_HOST, port=6379)
    pubsub = redis_client.pubsub()
    await pubsub.subscribe(CHANNEL)

    try:
        while True:
            message = await pubsub.get_message(ignore_subscribe_messages=True)
            if message:
                print(f"IN MESSAGE: {message['data']}, {type(message['data'])}")
                data = json.loads(message["data"])
                await ws.send_json(data)
            await asyncio.sleep(0.1)

    except WebSocketDisconnect:
        print(f"WebSocket disconnected for user {user_id}")
        await pubsub.unsubscribe(CHANNEL)
