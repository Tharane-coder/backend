from fastapi import FastAPI, BackgroundTasks, status
from datetime import datetime
from .schemas import TransactionIn
from .database import supabase
from .background import process_transaction
# from .database import ensure_table_exists

app = FastAPI()


@app.get("/")
async def health_check():
    return {
        "status": "HEALTHY",
        "current_time": datetime.utcnow().isoformat()
    }

@app.post("/v1/webhooks/transactions", status_code=status.HTTP_202_ACCEPTED)
async def receive_webhook(data: TransactionIn, background_tasks: BackgroundTasks):
    # Idempotency: check if transaction already exists
    existing = supabase.table("transactions").select("*").eq("transaction_id", data.transaction_id).execute()
    if existing.data:
        return {"message": "Duplicate webhook ignored"}

    # Insert with PROCESSING state
    supabase.table("transactions").insert({
        **data.dict(),
        "status": "PROCESSING",
        "created_at": datetime.utcnow().isoformat(),
        "processed_at": None
    }).execute()

    # Process in background
    background_tasks.add_task(process_transaction, data.dict())

    return {"message": "Accepted"}

@app.get("/v1/transactions/{transaction_id}")
async def get_transaction(transaction_id: str):
    result = supabase.table("transactions").select("*").eq("transaction_id", transaction_id).execute()
    if not result.data:
        return {"error": "Transaction not found"}
    return result.data[0]
