import requests
from datetime import datetime
from decimal import Decimal
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert
from models.customer import Customer
import os

FLASK_API_URL = os.getenv("FLASK_API_URL", "http://localhost:5000")

def fetch_all_customers_from_flask():
    """
    Fetch all customers from Flask API with pagination handling
    Returns list of customer dictionaries
    """
    all_customers = []
    page = 1
    limit = 100  # Fetch in batches of 100
    
    while True:
        try:
            # Make request to Flask API
            response = requests.get(
                f"{FLASK_API_URL}/api/customers",
                params={"page": page, "limit": limit},
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            customers = data.get("data", [])
            
            if not customers:
                break
            
            all_customers.extend(customers)
            
            # Check if we've fetched all pages
            total_pages = data.get("total_pages", 1)
            if page >= total_pages:
                break
            
            page += 1
            
        except requests.RequestException as e:
            raise Exception(f"Failed to fetch customers from Flask API: {str(e)}")
    
    return all_customers

def parse_customer_data(customer_dict):
    """
    Parse customer data and convert to proper types for database
    """
    try:
        # Parse date_of_birth
        date_of_birth = None
        if customer_dict.get("date_of_birth"):
            date_of_birth = datetime.strptime(
                customer_dict["date_of_birth"], "%Y-%m-%d"
            ).date()
        
        # Parse created_at
        created_at = None
        if customer_dict.get("created_at"):
            created_at = datetime.fromisoformat(
                customer_dict["created_at"].replace("Z", "+00:00")
            )
        
        # Parse account_balance
        account_balance = None
        if customer_dict.get("account_balance") is not None:
            account_balance = Decimal(str(customer_dict["account_balance"]))
        
        return {
            "customer_id": customer_dict["customer_id"],
            "first_name": customer_dict["first_name"],
            "last_name": customer_dict["last_name"],
            "email": customer_dict["email"],
            "phone": customer_dict.get("phone"),
            "address": customer_dict.get("address"),
            "date_of_birth": date_of_birth,
            "account_balance": account_balance,
            "created_at": created_at
        }
    except Exception as e:
        raise Exception(f"Failed to parse customer data: {str(e)}")

def upsert_customers(db: Session, customers_data: list):
    """
    Upsert customers into database (insert or update if exists)
    Returns number of records processed
    """
    records_processed = 0
    
    try:
        for customer_dict in customers_data:
            # Parse customer data
            parsed_data = parse_customer_data(customer_dict)
            
            # Use PostgreSQL INSERT ... ON CONFLICT for upsert
            stmt = insert(Customer).values(**parsed_data)
            stmt = stmt.on_conflict_do_update(
                index_elements=['customer_id'],
                set_={
                    'first_name': stmt.excluded.first_name,
                    'last_name': stmt.excluded.last_name,
                    'email': stmt.excluded.email,
                    'phone': stmt.excluded.phone,
                    'address': stmt.excluded.address,
                    'date_of_birth': stmt.excluded.date_of_birth,
                    'account_balance': stmt.excluded.account_balance,
                    'created_at': stmt.excluded.created_at
                }
            )
            
            db.execute(stmt)
            records_processed += 1
        
        db.commit()
        return records_processed
        
    except Exception as e:
        db.rollback()
        raise Exception(f"Failed to upsert customers: {str(e)}")

def ingest_customers_from_flask(db: Session):
    """
    Main ingestion function: fetch from Flask and upsert to database
    """
    # Fetch all customers from Flask API
    customers_data = fetch_all_customers_from_flask()
    
    # Upsert customers into database
    records_processed = upsert_customers(db, customers_data)
    
    return records_processed
