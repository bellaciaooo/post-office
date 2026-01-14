from kafka import KafkaConsumer
import json
import os
import time

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")

def connect():
    while True:
        try:
            return KafkaConsumer(
                "mail-events",
                bootstrap_servers=KAFKA_BOOTSTRAP,
                auto_offset_reset="earliest",
                enable_auto_commit=True,
                group_id="tracking-service",
                value_deserializer=lambda v: json.loads(v.decode("utf-8"))
            )
        except Exception:
            print("Kafka not ready, retrying...")
            time.sleep(5)

consumer = connect()

print("Tracking service listening for events...")

for message in consumer:
    event = message.value
    print("Tracking received event:", event)
