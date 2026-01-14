from kafka import KafkaConsumer
import json
import os
import time
from app.redis_pubsub import publish

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")

def connect():
    while True:
        try:
            return KafkaConsumer(
                "mail-events",
                bootstrap_servers=KAFKA_BOOTSTRAP,
                auto_offset_reset="earliest",
                group_id="notification-service",
                value_deserializer=lambda v: json.loads(v.decode("utf-8"))
            )
        except Exception:
            print("Kafka not ready for notifications, retrying...")
            time.sleep(5)

consumer = connect()
print("Notification service listening to Kafka...")

for message in consumer:
    event = message.value
    print("Notification event:", event)
    publish(event)
