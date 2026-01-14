from fastapi import FastAPI, Depends, Request
from app.core.security import get_current_user
import os, httpx

USER_SERVICE_URL = os.getenv(
    "USER_SERVICE_URL",
    "http://user-service:8000"
)

MAIL_SERVICE_URL = os.getenv(
    "MAIL_SERVICE_URL",
    "http://mail-service:8000"
)

# user=Depends(get_current_user) --> endpoint secure!!


app = FastAPI(title="Digital Post Office - API Gateway")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/secure")
def secure_endpoint(user=Depends(get_current_user)):
    return {
        "message": "You are authenticated",
        "user": user
    }

@app.post("/login")
async def login(request: Request):
    print(await request.body())
    body = await request.json()

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{USER_SERVICE_URL}/login",
            json=body,
            headers={
                "Authorization": request.headers.get("Authorization", "")
            }
        )

    return response.json()


@app.post("/mail")
async def mail(request: Request):
    body = await request.json()

    async with httpx.AsyncClient() as client:
        
        response = await client.post(
            f"{MAIL_SERVICE_URL}/mail",
            json=body,
            # headers={
            #     "Authorization": request.headers.get("Authorization", "")
            # }
        )

    return response.json()

