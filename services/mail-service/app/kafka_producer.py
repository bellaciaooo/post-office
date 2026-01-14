from kafka import KafkaProducer
import json
import os
import time

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
TOPIC = "mail-events"

def create_producer():
    while True:
        try:
            return KafkaProducer(
                bootstrap_servers=KAFKA_BOOTSTRAP,
                value_serializer=lambda v: json.dumps(v).encode("utf-8")
            )
        except Exception:
            print("Kafka not ready, retrying in 5 seconds...")
            time.sleep(5)

producer = create_producer()

def publish_event(event: dict):
    producer.send(TOPIC, event)
    producer.flush()
