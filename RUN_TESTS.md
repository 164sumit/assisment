# Backend Developer Technical Assessment - Test Documentation

## Test Instructions

Run the following commands in your terminal to test all endpoints.

### Prerequisites
- Docker Desktop must be running
- Services must be started with `docker-compose up -d`

---

## Part 1: Test Flask Mock Server

### 1.1 Health Check
```bash
curl -s http://localhost:5000/api/health
```
**Expected:** `{"status": "healthy"}`

### 1.2 Get All Customers (Paginated)
```bash
curl -s "http://localhost:5000/api/customers?page=1&limit=5"
```
**Expected:** JSON with customer data, total, page, limit, total_pages

### 1.3 Get Single Customer (ID: 1)
```bash
curl -s http://localhost:5000/api/customers/1
```
**Expected:** Customer record for John Doe

### 1.4 Get Non-existent Customer (404)
```bash
curl -s http://localhost:5000/api/customers/999
```
**Expected:** `{"error": "Customer not found"}` with 404 status

---

## Part 2: Test FastAPI Pipeline

### 2.1 Ingest Data from Flask
```bash
curl -s -X POST http://localhost:8000/api/ingest
```
**Expected:** `{"status": "success", "records_processed": 20}`

### 2.2 Get Customers from Database
```bash
curl -s "http://localhost:8000/api/customers?page=1&limit=5"
```
**Expected:** List of customers from PostgreSQL

### 2.3 Get Single Customer from Database
```bash
curl -s http://localhost:8000/api/customers/1
```
**Expected:** Customer record from database

### 2.4 Get Non-existent Customer from Database
```bash
curl -s http://localhost:8000/api/customers/999
```
**Expected:** 404 error

---

## Part 3: Data Flow Verification

### Step 1: Get Customer 5 from Flask
```bash
curl -s http://localhost:5000/api/customers/5
```

### Step 2: Get Customer 5 from FastAPI/PostgreSQL
```bash
curl -s http://localhost:8000/api/customers/5
```

**Verify:** Both responses should contain the same customer data (Michael Brown)

---

## Quick Test (All-in-One)

Copy and paste this entire block into your terminal:

```bash
echo "=== Flask Health ===" && curl -s http://localhost:5000/api/health && echo -e "\n\n=== Flask Customers ===" && curl -s "http://localhost:5000/api/customers?page=1&limit=2" && echo -e "\n\n=== Flask Single Customer ===" && curl -s http://localhost:5000/api/customers/1 && echo -e "\n\n=== Ingest Data ===" && curl -s -X POST http://localhost:8000/api/ingest && echo -e "\n\n=== FastAPI Customers ===" && curl -s "http://localhost:8000/api/customers?page=1&limit=2" && echo -e "\n\n=== FastAPI Single Customer ===" && curl -s http://localhost:8000/api/customers/1 && echo -e "\n\n=== Done ==="
```

---

## Expected Workflow

```
1. Flask serves customer data from JSON file
   ↓
2. FastAPI /api/ingest fetches data from Flask
   ↓
3. FastAPI upserts data into PostgreSQL
   ↓
4. FastAPI /api/customers queries PostgreSQL
   ↓
5. API returns data to user
```

---

## Troubleshooting

### Services not responding?
```bash
docker-compose ps
docker-compose logs pipeline-service
docker-compose restart
```

### Database connection error?
```bash
docker-compose down -v
docker-compose up --build -d
sleep 15
curl -s -X POST http://localhost:8000/api/ingest
```

---

## Success Criteria

- [ ] Flask serves 20 customers with pagination
- [ ] Flask returns 404 for non-existent customers
- [ ] FastAPI successfully ingests data from Flask
- [ ] FastAPI returns customers from PostgreSQL
- [ ] Data flows correctly from Flask → FastAPI → PostgreSQL
- [ ] All endpoints respond within 5 seconds
