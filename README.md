# Backend Developer Technical Assessment

This project implements a data pipeline with three Docker services:
1. Flask API - Mock customer data server
2. FastAPI - Data ingestion pipeline
3. PostgreSQL - Data storage

## Architecture

```
Flask (JSON) → FastAPI (Ingest) → PostgreSQL → API Response
```

## Services

### 1. Flask Mock Server (`mock-server`)
- Serves customer data from JSON file
- Port: 5000
- Endpoints:
  - `/api/customers` - Paginated list (page,limit params)
  - `/api/customers/{id}` - Single customer
  - `/api/health` - Health check

### 2. FastAPI Pipeline (`pipeline-service`)
- Ingests data from Flask into PostgreSQL
- Port: 8000
- Endpoints:
  - `POST /api/ingest` - Fetch all data from Flask and upsert into PostgreSQL
  - `GET /api/customers` - Paginated results from database
  - `GET /api/customers/{id}` - Single customer

## Setup

1. Make sure Docker Desktop is running
2. Run `docker-compose up -d` to start all services
3. Access the services at:
   - Flask API: http://localhost:5000
   - FastAPI: http://localhost:8000

## Testing

```bash
# Test Flask server
curl http://localhost:5000/api/customers?page=1&limit=5

# Ingest data
curl -X POST http://localhost:8000/api/ingest

# Get customers from database
curl http://localhost:8000/api/customers?page=1&limit=5
```

## Project Structure

```
project-root/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── app.py
│   ├── data/customers.json
│   ├── Dockerfile
│   └── requirements.txt
└── pipeline-service/
    ├── main.py
    ├── models/customer.py
    ├── services/ingestion.py
    ├── database.py
    ├── Dockerfile
    └── requirements.txt
```