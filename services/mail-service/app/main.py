from fastapi import FastAPI, Depends
from pydantic import BaseModel
from app.rabbitmq import publish_command

MAIL_COMMANDS_QUEUE = "mail_commands"

app = FastAPI(title="Mail Service")

class CreateMailRequest(BaseModel):
    recipient: str
    content: str

@app.post("/mail")
def create_mail(data: CreateMailRequest):
    command = {
        "type": "CreateMailCommand",
        "recipient": data.recipient,
        "content": data.content
    }

    publish_command(MAIL_COMMANDS_QUEUE, command)

    return {
        "status": "queued",
        "message": "Mail creation queued"
    }
