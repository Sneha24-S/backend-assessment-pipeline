from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db, init_db
from models.customer import Customer
from services.ingestion import ingest_customers_from_flask
from contextlib import asynccontextmanager
import time

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup: Initialize database
    print("Initializing database...")
    max_retries = 30
    retry_delay = 2
    
    for attempt in range(max_retries):
        try:
            init_db()
            print("Database initialized successfully!")
            break
        except Exception as e:
            if attempt < max_retries - 1:
                print(f"Database connection failed (attempt {attempt + 1}/{max_retries}). Retrying in {retry_delay}s...")
                time.sleep(retry_delay)
            else:
                print(f"Failed to initialize database after {max_retries} attempts: {e}")
                raise
    
    yield
    # Shutdown: cleanup if needed
    print("Shutting down...")

app = FastAPI(
    title="Customer Data Pipeline",
    description="FastAPI service for ingesting customer data from Flask to PostgreSQL",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/")
def read_root():
    """Root endpoint"""
    return {
        "message": "Customer Data Pipeline API",
        "version": "1.0.0",
        "endpoints": {
            "ingest": "POST /api/ingest",
            "customers": "GET /api/customers",
            "customer_by_id": "GET /api/customers/{id}"
        }
    }

@app.post("/api/ingest")
def ingest_data(db: Session = Depends(get_db)):
    """
    Ingest customer data from Flask API into PostgreSQL
    - Fetches all data from Flask (handles pagination automatically)
    - Upserts into PostgreSQL (updates if exists, inserts if not)
    """
    try:
        records_processed = ingest_customers_from_flask(db)
        
        return {
            "status": "success",
            "records_processed": records_processed,
            "message": f"Successfully ingested {records_processed} customer records"
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ingestion failed: {str(e)}"
        )

@app.get("/api/customers")
def get_customers(
    page: int = Query(1, ge=1, description="Page number (starting from 1)"),
    limit: int = Query(10, ge=1, le=100, description="Number of records per page"),
    db: Session = Depends(get_db)
):
    """
    Get paginated list of customers from database
    - page: Page number (default: 1)
    - limit: Records per page (default: 10, max: 100)
    """
    try:
        # Get total count
        total = db.query(Customer).count()
        
        # Calculate pagination
        skip = (page - 1) * limit
        
        # Query customers with pagination
        customers = db.query(Customer).offset(skip).limit(limit).all()
        
        # Convert to dictionaries
        customer_list = [customer.to_dict() for customer in customers]
        
        return {
            "data": customer_list,
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve customers: {str(e)}"
        )

@app.get("/api/customers/{customer_id}")
def get_customer_by_id(customer_id: str, db: Session = Depends(get_db)):
    """
    Get a single customer by ID
    Returns 404 if customer not found
    """
    try:
        customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
        
        if customer is None:
            raise HTTPException(
                status_code=404,
                detail=f"Customer with ID '{customer_id}' not found"
            )
        
        return {
            "data": customer.to_dict()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve customer: {str(e)}"
        )

@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    """Health check endpoint with database connectivity test"""
    try:
        # Test database connection
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"
    
    return {
        "status": "healthy",
        "service": "FastAPI Pipeline Service",
        "database": db_status
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
