import os
import pika
import json

def publish_job(job_id: int):
    host = os.getenv("RABBITMQ_HOST", "localhost")
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=host)
    )

    channel=connection.channel()

    channel.queue_declare(queue='jobs')
    message=json.dumps({"job_id":job_id})

    channel.basic_publish(
        exchange='',
        routing_key='jobs',
        body=message
    )

    connection.close()