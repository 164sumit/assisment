import asyncio
import aiohttp
from sqlalchemy.orm import Session
from datetime import datetime
from models.customer import Customer
import logging

logger = logging.getLogger(__name__)

async def fetch_all_customers():
    """Fetch all customers from Flask API with pagination"""
    customers = []
    page = 1
    limit = 10

    try:
        async with aiohttp.ClientSession() as session:
            while True:
                async with session.get(f"http://mock-server:5000/api/customers?page={page}&limit={limit}") as response:
                    if response.status != 200:
                        raise aiohttp.ClientError(f"Failed to fetch data from mock server: {response.status}")

                    data = await response.json()
                    customers.extend(data["data"])

                    # Check if we've reached the last page
                    if page >= data.get("total_pages", 1):
                        break
                    page += 1

        return customers
    except Exception as e:
        logger.error(f"Error fetching customers from mock server: {str(e)}")
        raise

def upsert_customers(db: Session, customers_data):
    """Upsert customers into PostgreSQL database"""
    try:
        for customer_data in customers_data:
            # Convert customer data to match our model
            customer = Customer(
                customer_id=str(customer_data["customer_id"]),
                first_name=customer_data["first_name"],
                last_name=customer_data["last_name"],
                email=customer_data["email"],
                phone=customer_data.get("phone"),
                address=customer_data.get("address"),
                date_of_birth=datetime.strptime(customer_data["date_of_birth"], "%Y-%m-%d").date() if customer_data.get("date_of_birth") else None,
                account_balance=float(customer_data["account_balance"]) if customer_data.get("account_balance") else None,
                created_at=datetime.fromisoformat(customer_data["created_at"].replace('Z', '+00:00')) if customer_data.get("created_at") else None
            )

            # Upsert logic
            existing_customer = db.query(Customer).filter(Customer.customer_id == customer.customer_id).first()
            if existing_customer:
                # Update existing customer
                existing_customer.first_name = customer.first_name
                existing_customer.last_name = customer.last_name
                existing_customer.email = customer.email
                existing_customer.phone = customer.phone
                existing_customer.address = customer.address
                existing_customer.date_of_birth = customer.date_of_birth
                existing_customer.account_balance = customer.account_balance
                existing_customer.created_at = customer.created_at
            else:
                # Add new customer
                db.add(customer)

        db.commit()
    except Exception as e:
        logger.error(f"Error during upsert operation: {str(e)}")
        db.rollback()
        raise