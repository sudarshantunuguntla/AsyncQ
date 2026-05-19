# AsynQ

An asynchronous job processing backend built with **FastAPI**, **PostgreSQL**, and **RabbitMQ**. Jobs are submitted via a REST API, queued in RabbitMQ, and processed asynchronously by a background worker — all running in Docker.

---

## Architecture

```
Client
  │
  ▼
FastAPI (REST API)
  │  saves job to DB (PENDING)
  │  publishes job_id to RabbitMQ
  ▼
PostgreSQL ◄──── Worker (consumes from RabbitMQ, updates job status)
                    │
                 RabbitMQ
```

**Job lifecycle:**
```
PENDING → PROCESSING → COMPLETED
                     → FAILED (after 3 retries)
```

---

## Tech Stack

| Layer        | Technology              |
|--------------|-------------------------|
| API          | FastAPI + Uvicorn       |
| Database     | PostgreSQL 15           |
| Message Queue| RabbitMQ 3              |
| ORM          | SQLAlchemy 2            |
| Validation   | Pydantic v2             |
| Containers   | Docker + Docker Compose |

---

## Project Structure

```
AI-Job-Backend/
├── app/
│   ├── db/
│   │   └── database.py       # DB engine, session, base
│   ├── models/
│   │   └── job.py            # SQLAlchemy Job model
│   ├── schemas/
│   │   └── job.py            # Pydantic request/response schemas
│   ├── services/
│   │   └── queue.py          # RabbitMQ publish logic
│   ├── main.py               # FastAPI app and routes
│   └── worker.py             # RabbitMQ consumer and job processor
├── .env                      # Environment variables (not committed)
├── .env.example              # Environment variable template
├── Dockerfile                # Container image definition
├── docker-compose.yml        # Multi-container orchestration
└── requirements.txt          # Python dependencies
```

---

## Getting Started

### Prerequisites
- [Docker](https://www.docker.com/) and Docker Compose installed

### 1. Clone the repository
```bash
git clone https://github.com/<your-username>/asynq.git
cd asynq
```

### 2. Set up environment variables
```bash
cp .env.example .env
```
Edit `.env` if you want to change credentials (defaults work out of the box).

### 3. Start the full stack
```bash
docker-compose up -d
```

This starts 4 containers in the correct order:
| Container    | Description                        | Port  |
|--------------|------------------------------------|-------|
| `postgres-db`| PostgreSQL database                | 5432  |
| `rabbitmq`   | RabbitMQ message broker            | 5672  |
| `api`        | FastAPI REST API                   | 8000  |
| `worker`     | Background job processor           | —     |

### 4. Verify everything is running
```bash
docker ps
```

---

## API Reference

Interactive docs available at: **http://localhost:8000/docs**

---

### `GET /`
Health check.

**Response**
```json
{
  "status": "ok",
  "message": "Backend is running"
}
```

---

### `POST /jobs`
Create and queue a new job.

**Request Body**
```json
{
  "type": "text_processing",
  "input_data": "Hello World"
}
```

**Response** `201 Created`
```json
{
  "id": 1,
  "type": "text_processing",
  "input_data": "Hello World",
  "status": "PENDING",
  "result": null,
  "retry_count": 0,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

---

### `GET /jobs`
Retrieve all jobs.

**Response** `200 OK`
```json
[
  {
    "id": 1,
    "type": "text_processing",
    "input_data": "Hello World",
    "status": "COMPLETED",
    "result": "Processed: Hello World",
    "retry_count": 0,
    "created_at": "2024-01-01T00:00:00",
    "updated_at": "2024-01-01T00:00:00"
  }
]
```

---

### `GET /jobs/{job_id}`
Retrieve a single job by ID.

**Response** `200 OK` — returns the job object (same shape as above)

**Response** `404 Not Found`
```json
{
  "detail": "Job not found"
}
```

---

## Development Workflow

| Scenario                  | Command                          |
|---------------------------|----------------------------------|
| Start stack               | `docker-compose up -d`           |
| Stop stack                | `docker-compose down`            |
| API code change           | Save file — auto-reloads         |
| Worker code change        | `docker-compose restart worker`  |
| Dependency change         | `docker-compose up -d --build`   |
| View API logs             | `docker logs api -f`             |
| View worker logs          | `docker logs worker -f`          |

---

## RabbitMQ Management UI

Access at **http://localhost:15672**
- Username: `guest`
- Password: `guest`

Use this to monitor queues, message rates, and consumer status.
