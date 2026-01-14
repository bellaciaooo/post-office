from kafka import KafkaConsumer
import json
import os
import time
from handler import handle

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")

def connect():
    while True:
        try:
            return KafkaConsumer(
                "mail-events",
                bootstrap_servers=KAFKA_BOOTSTRAP,
                auto_offset_reset="earliest",
                group_id="faas-generate-receipt",
                value_deserializer=lambda v: json.loads(v.decode("utf-8"))
            )
        except Exception:
            print("Kafka not ready for FaaS, retrying...")
            time.sleep(5)

consumer = connect()
print("FaaS generate_receipt listening for events...")

for message in consumer:
    event = message.value
    if event.get("type") == "MailCreatedEvent":
        handle(event)

