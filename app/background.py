import asyncio
from .database import supabase
from datetime import datetime

async def process_transaction(transaction):
    txn_id = transaction["transaction_id"]

    # simulate delay (e.g., external API call)
    await asyncio.sleep(30)

    # mark as processed in Supabase
    supabase.table("transactions").update({
        "status": "PROCESSED",
        "processed_at": datetime.utcnow().isoformat()
    }).eq("transaction_id", txn_id).execute()
