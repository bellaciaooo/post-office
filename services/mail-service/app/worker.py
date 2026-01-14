import pika
import json
import os
import time

from app.kafka_producer import publish_event

MAIL_COMMANDS_QUEUE = "mail_commands"

RABBITMQ_HOST = os.getenv("RABBITMQ_HOST", "rabbitmq")

print("Here!!!!!")

def connect():
    while True:
        try:
            print("Connecting to RabbitMQ...")
            connection = pika.BlockingConnection(
                pika.ConnectionParameters(host=RABBITMQ_HOST)
            )
            print("Connected to RabbitMQ")
            return connection
        except pika.exceptions.AMQPConnectionError:
            print("RabbitMQ not ready, retrying in 5 seconds...")
            time.sleep(5)

connection = connect()
channel = connection.channel()

channel.queue_declare(queue=MAIL_COMMANDS_QUEUE, durable=True)

def callback(ch, method, properties, body):
    command = json.loads(body)
    print("Received command:", command)
    print("Creating mail for:", command["recipient"])

    # kafka do something when i receive command
    # trigger event
    event = {
        "type": "MailCreatedEvent",
        "recipient": command["recipient"],
        "content": command["content"]
    }

    publish_event(event)
    print("Published MailCreatedEvent")


    ch.basic_ack(delivery_tag=method.delivery_tag)

publish_event({"type": "TestEvent"})
print("TestEvent published")

channel.basic_consume(
    queue=MAIL_COMMANDS_QUEUE,
    on_message_callback=callback
)

print("Mail worker started. Waiting for commands...")
channel.start_consuming()
