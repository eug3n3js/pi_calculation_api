# Pi Calculator API

Asynchronous Pi (π) calculation service built with FastAPI, Celery, and Redis. Calculate Pi with custom decimal precision using background tasks.

## Features

- 🚀 Asynchronous task processing with Celery
- 📊 Real-time progress tracking
- 🔢 High precision calculations (supports hundreds/thousands of decimal places)
- 🐳 Docker Compose setup for easy deployment
- 📚 Interactive API documentation (Swagger UI & ReDoc)

## Quick Start with Docker

1. **Clone the repository:**
```bash
git clone <repository-url>
cd task_celery
```

2. **Create `.env` file:**
```env
UVICORN_HOST=0.0.0.0
UVICORN_PORT=8000
UVICORN_WORKERS=1

CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0
```

3. **Start all services:**
```bash
docker-compose up --build
```

4. **Access the API:**
   - API: `http://localhost:8000`
   - Swagger UI: `http://localhost:8000/docs`

## API Endpoints

### Start Calculation
```bash
GET /calculate_pi?n=200
```

### Check Progress
```bash
GET /check_progress
```

Response example:
```json
{
  "state": "FINISHED",
  "progress": 1.0,
  "result": 3.141592653589793
}
```

## Local Development

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Start Redis:**
```bash
docker run -d -p 6379:6379 redis:7-alpine
```

3. **Start Celery worker:**
```bash
celery -A src.celery_tasks.pi_task:app worker --loglevel=info
```

4. **Start API server:**
```bash
python src/main.py
```

## Architecture

- **FastAPI**: REST API server
- **Celery**: Distributed task queue
- **Redis**: Message broker and result backend

## Algorithm

Uses the Leibniz formula for π:
```
π/4 = 1 - 1/3 + 1/5 - 1/7 + 1/9 - ...
```

## Notes

- For n ≤ 15: Results are returned as `float`
- For n > 15: Results are returned as `string` to preserve precision
- Calculation time increases with n (approximately n × 1000 iterations)

