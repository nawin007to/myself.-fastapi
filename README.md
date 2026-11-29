# myself.-fastapi

A small FastAPI starter project.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run

```powershell
$env:DATABASE_URL = "mysql+pymysql://YOUR_USER:YOUR_PASSWORD@localhost:3306/shop_db"
fastapi dev app/main.py
```

Replace `YOUR_USER` and `YOUR_PASSWORD` with your MySQL credentials. Create the `shop_db` database first.

Open `http://127.0.0.1:8000/docs` for the interactive API docs.
