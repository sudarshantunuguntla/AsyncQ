import os
import json
import pika
from datetime import datetime

from sqlalchemy.orm import Session

from app.db.database import SessionLocal
from app.models.job import Job


def process_job(job: Job):
    print(f"Processing job {job.id} of type '{job.type}'")
    job.result = f"Processed: {job.input_data}"
    job.status = "COMPLETED"


def callback(ch, method, properties, body):
    data = json.loads(body)
    job_id = data["job_id"]
    db: Session = SessionLocal()
    try:
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            print(f"Job {job_id} not found — discarding message")
            ch.basic_ack(delivery_tag=method.delivery_tag)
            return

        job.status = "PROCESSING"
        job.updated_at = datetime.utcnow()
        db.commit()

        process_job(job)
        db.commit()

        print(f"Job {job_id} completed successfully")
        ch.basic_ack(delivery_tag=method.delivery_tag)

    except Exception as e:
        print(f"Error processing job {job_id}: {e}")
        job.retry_count += 1

        if job.retry_count >= 3:
            job.status = "FAILED"
            print(f"Job {job_id} permanently failed after 3 attempts")
            db.commit()
            ch.basic_ack(delivery_tag=method.delivery_tag)
        else:
            job.status = "PENDING"
            db.commit()
            print(f"Retrying job {job_id} (attempt {job.retry_count})")
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)

    finally:
        db.close()


def start_worker():
    host = os.getenv("RABBITMQ_HOST", "localhost")
    connection = pika.BlockingConnection(pika.ConnectionParameters(host=host))
    channel = connection.channel()
    channel.queue_declare(queue="jobs")
    channel.basic_consume(queue="jobs", on_message_callback=callback, auto_ack=False)
    print("Worker started — waiting for jobs...")
    channel.start_consuming()


if __name__ == "__main__":
    start_worker()
