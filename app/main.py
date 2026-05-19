from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import Base, engine, get_db
from app.models.job import Job
from app.schemas.job import JobCreate, JobResponse
from app.services.queue import publish_job


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="AsynQ",
    description="Async job processing API using FastAPI, PostgreSQL, and RabbitMQ",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "message": "Backend is running"}


@app.post("/jobs", response_model=JobResponse, status_code=201, tags=["Jobs"])
def create_job(job: JobCreate, db: Session = Depends(get_db)):
    new_job = Job(type=job.type, input_data=job.input_data, status="PENDING")
    db.add(new_job)
    db.commit()
    db.refresh(new_job)
    publish_job(new_job.id)
    return new_job


@app.get("/jobs", response_model=List[JobResponse], tags=["Jobs"])
def get_all_jobs(db: Session = Depends(get_db)):
    return db.query(Job).all()


@app.get("/jobs/{job_id}", response_model=JobResponse, tags=["Jobs"])
def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job
