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
$env:SECRET_KEY = python -c "import secrets; print(secrets.token_urlsafe(32))"
fastapi dev app/main.py
```

Replace `YOUR_USER` and `YOUR_PASSWORD` with your MySQL credentials. Create the `shop_db` database first. Set `SECRET_KEY` to a fresh random value before starting the app, and keep it private.

Open `http://127.0.0.1:8000/docs` for the interactive API docs.

## Register

Use `POST /auth/register` with JSON containing `username`, `email`, and `password`. The password must be 8–128 characters. The API stores an Argon2 hash and returns the user's public fields, never the password hash. Usernames and emails must be unique.

Example request:

```json
{
  "username": "demo_user",
  "email": "demo@example.com",
  "password": "ChangeThis123!"
}
```

## Login

After registering, use `POST /auth/login` with form fields `username` and `password` to receive a bearer access token. The token expires after 30 minutes. Send it as `Authorization: Bearer <token>` to `GET /auth/me` to retrieve the signed-in user's public profile.

Passwords in the `user` table must be Argon2 hashes. If the table already exists with the previous `password_hash` column size, update it once in MySQL:

```sql
ALTER TABLE `user` MODIFY COLUMN password_hash VARCHAR(255) NOT NULL;
```

## Authorization

All `/Employee` routes require a bearer token. Any signed-in user can read employee data. Only users with `role = 'admin'` can create, update, or delete employee records. Promote an account to admin in MySQL with:

```sql
UPDATE `user` SET role = 'admin' WHERE username = 'your_username';
```
