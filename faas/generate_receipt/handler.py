import json
from datetime import datetime

def handle(event):
    """
    event = MailCreatedEvent from Kafka
    """
    receipt = {
        "type": "DeliveryReceipt",
        "recipient": event["recipient"],
        "content": event["content"],
        "generated_at": datetime.utcnow().isoformat()
    }

    print("Generated receipt:", receipt)
    return receipt
