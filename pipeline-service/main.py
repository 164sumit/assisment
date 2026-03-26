from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
import asyncio
import aiohttp
from sqlalchemy.orm import Session
from datetime import datetime
import os
import logging
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import from other modules
from database import engine, SessionLocal, Base
from models.customer import Customer
from services.ingestion import fetch_all_customers, upsert_customers

# FastAPI app
app = FastAPI(title="Customer Data Pipeline", version="1.0.0")

# Models
class CustomerIn(BaseModel):
    customer_id: int
    first_name: str
    last_name: str
    email: str
    phone: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[str] = None
    account_balance: Optional[float] = None
    created_at: Optional[str] = None

class CustomerOut(BaseModel):
    customer_id: str
    first_name: str
    last_name: str
    email: str
    phone: Optional[str] = None
    address: Optional[str] = None
    date_of_birth: Optional[datetime] = None
    account_balance: Optional[float] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class IngestResponse(BaseModel):
    status: str
    records_processed: int

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Create tables on startup
@app.on_event("startup")
async def startup_event():
    logger.info("Starting up and creating database tables...")
    # Wait for database to be ready
    max_retries = 30
    for i in range(max_retries):
        try:
            Base.metadata.create_all(bind=engine)
            logger.info("Database tables created successfully")
            return
        except Exception as e:
            logger.warning(f"Database not ready, retrying ({i+1}/{max_retries}): {str(e)}")
            await asyncio.sleep(1)
    logger.error("Could not connect to database after all retries")

# Ingest endpoint
@app.post("/api/ingest", response_model=IngestResponse)
async def ingest_customers():
    try:
        logger.info("Starting customer ingestion process")

        # Fetch all customers from Flask API
        customers = await fetch_all_customers()
        logger.info(f"Fetched {len(customers)} customers from mock server")

        # Get database session
        db = next(get_db())

        # Upsert customers into PostgreSQL
        upsert_customers(db, customers)

        logger.info(f"Successfully processed {len(customers)} customers")

        return IngestResponse(
            status="success",
            records_processed=len(customers)
        )
    except aiohttp.ClientError as e:
        logger.error(f"Client error during ingestion: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to connect to mock server: {str(e)}")
    except Exception as e:
        logger.error(f"Unexpected error during ingestion: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error during ingestion: {str(e)}")

# Get all customers from database
@app.get("/api/customers")
def get_customers(page: int = 1, limit: int = 10, db: Session = Depends(get_db)):
    try:
        if page < 1 or limit < 1:
            raise HTTPException(status_code=400, detail="Page and limit must be positive integers")

        offset = (page - 1) * limit
        customers = db.query(Customer).offset(offset).limit(limit).all()

        # Convert to response model
        result = []
        for c in customers:
            result.append({
                "customer_id": c.customer_id,
                "first_name": c.first_name,
                "last_name": c.last_name,
                "email": c.email,
                "phone": c.phone,
                "address": c.address,
                "date_of_birth": c.date_of_birth.isoformat() if c.date_of_birth else None,
                "account_balance": float(c.account_balance) if c.account_balance else None,
                "created_at": c.created_at.isoformat() if c.created_at else None
            })
        return result
    except Exception as e:
        logger.error(f"Error retrieving customers: {str(e)}")
        raise HTTPException(status_code=500, detail="Error retrieving customers")

# Get single customer by ID
@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    try:
        customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")

        return {
            "customer_id": customer.customer_id,
            "first_name": customer.first_name,
            "last_name": customer.last_name,
            "email": customer.email,
            "phone": customer.phone,
            "address": customer.address,
            "date_of_birth": customer.date_of_birth.isoformat() if customer.date_of_birth else None,
            "account_balance": float(customer.account_balance) if customer.account_balance else None,
            "created_at": customer.created_at.isoformat() if customer.created_at else None
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving customer {customer_id}: {str(e)}")
        raise HTTPException(status_code=500, detail="Error retrieving customer")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)