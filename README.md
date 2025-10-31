## Backend (FastAPI) – Setup and Run

### Prerequisites
- Python 3.10+ installed and on PATH
- A Supabase project with `SUPABASE_URL` and `SUPABASE_KEY`

### 1) Create and activate a virtual environment (Windows PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

If activation is blocked, run this in the same PowerShell session, then try again:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### 2) Install dependencies
```powershell
pip install -r requirements.txt
```

### 3) Configure environment variables
Create a `.env` file in the project root (same folder as this README):
```env
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_anon_or_service_key
```

These are loaded by `app/database.py` via `python-dotenv`.

### 4) Run the API server
Using uvicorn (recommended):
```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Alternative (module form):
```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000` to check health, and `http://127.0.0.1:8000/docs` for the Swagger UI.

### API Overview
- `GET /` – Health check
- `POST /v1/webhooks/transactions` – Accepts a transaction webhook (processed in background)
- `GET /v1/transactions/{transaction_id}` – Fetch a transaction record

#### Example webhook payload
```json
{
  "transaction_id": "txn_123",
  "source_account": "ACCT_SOURCE",
  "destination_account": "ACCT_DEST",
  "amount": 100.5,
  "currency": "USD"
}
```

#### Quick test (PowerShell)
```powershell
$body = @{ 
  transaction_id = "txn_123" 
  source_account = "ACCT_SOURCE" 
  destination_account = "ACCT_DEST" 
  amount = 100.5 
  currency = "USD" 
} | ConvertTo-Json

Invoke-RestMethod -Method Post `
  -Uri http://127.0.0.1:8000/v1/webhooks/transactions `
  -ContentType 'application/json' `
  -Body $body

Invoke-RestMethod -Method Get `
  -Uri http://127.0.0.1:8000/v1/transactions/txn_123
```

### Supabase Table
Create a `transactions` table with at least these columns:
- `transaction_id` (text, primary key or unique)
- `source_account` (text)
- `destination_account` (text)
- `amount` (numeric/float)
- `currency` (text)
- `status` (text)
- `created_at` (timestamp/text)
- `processed_at` (timestamp/text, nullable)

Notes:
- The webhook is idempotent on `transaction_id` (duplicates are ignored).
- Processing is simulated with a ~30s delay before marking as `PROCESSED`.

#### SQL: Create table and index
```sql
CREATE TABLE IF NOT EXISTS public.transactions (

    transaction_id TEXT PRIMARY KEY,

    source_account TEXT NOT NULL,

    destination_account TEXT NOT NULL,

    amount NUMERIC(12, 2) NOT NULL,

    currency TEXT NOT NULL,

    status TEXT DEFAULT 'PROCESSING',

    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    processed_at TIMESTAMP WITH TIME ZONE NULL

);


-- Optional: Create index on created_at for faster lookups
CREATE INDEX IF NOT EXISTS idx_transactions_created_at
ON public.transactions (created_at DESC);
```


