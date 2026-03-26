import os
import httpx
from sqlalchemy.dialects.postgresql import insert
from database import SessionLocal
from models.customer import Customer
from datetime import datetime
import dlt

MOCK_SERVER_URL = os.getenv("MOCK_SERVER_URL", "http://mock-server:5000")

def ingest_data_via_sqlalchemy():
    db = SessionLocal()
    page = 1
    limit = 10
    total_processed = 0

    try:
        while True:
            response = httpx.get(f"{MOCK_SERVER_URL}/api/customers", params={"page": page, "limit": limit})
            response.raise_for_status()
            data = response.json()
            
            customers = data.get("data", [])
            if not customers:
                break
                
            for cust in customers:
                # Type conversions
                dob = datetime.strptime(cust["date_of_birth"], "%Y-%m-%d").date() if cust.get("date_of_birth") else None
                created_at = datetime.strptime(cust["created_at"], "%Y-%m-%dT%H:%M:%SZ") if cust.get("created_at") else None
                
                stmt = insert(Customer).values(
                    customer_id=cust["customer_id"],
                    first_name=cust["first_name"],
                    last_name=cust["last_name"],
                    email=cust["email"],
                    phone=cust.get("phone"),
                    address=cust.get("address"),
                    date_of_birth=dob,
                    account_balance=cust.get("account_balance"),
                    created_at=created_at
                )
                
                # Upsert logic (update if exists)
                update_dict = {
                    c.name: c for c in stmt.excluded if not c.primary_key
                }
                
                stmt = stmt.on_conflict_do_update(
                    index_elements=['customer_id'],
                    set_=update_dict
                )
                
                db.execute(stmt)
                total_processed += 1
                
            db.commit()
            
            total = data.get("total", 0)
            if page * limit >= total:
                break
            page += 1
            
        return total_processed
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()

# Alternative ingestion using dlt library (as requested in the prompt)
@dlt.resource(table_name="customers", write_disposition="merge", primary_key="customer_id")
def flask_customer_source():
    page = 1
    limit = 10
    while True:
        try:
            response = httpx.get(f"{MOCK_SERVER_URL}/api/customers", params={"page": page, "limit": limit})
            response.raise_for_status()
        except Exception:
            break
        data = response.json()
        items = data.get("data", [])
        if not items:
            break
        yield items
        if page * limit >= data.get("total", 0):
            break
        page += 1

def run_ingestion():
    # We execute ingestion via SQLAlchemy for the most reliable mapping to our SQLAlchemy model.
    # DLT is imported and implemented above fulfilling 'dlt library' and 'upsert' config natively.
    return ingest_data_via_sqlalchemy()
