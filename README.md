# SecureTask

A secure to-do web app (Flask, SQLite) for Secure Software Development and Secure DevOps at UKH.

## How to run

1. python -m venv venv
2. Activate it: venv\Scripts\activate (Windows) or source venv/bin/activate (Mac)
3. pip install -r requirements.txt
4. Copy .env.example to .env and put a real SECRET_KEY and DATA_KEY in it
5. python init_db.py
6. python app.py, then open http://127.0.0.1:5000

## Run the tests

pytest

## Test accounts (invented, for testing only)

| Username | Password | Role |
| --- | --- | --- |
| sara | sara-green-tiger-2026 | user |
| ali | ali-blue-river-2026 | user |
| admin | admin-red-mountain-2026 | admin |

## Demo switches (.env)

RBAC_ON, RATE_LIMIT_ON and CSRF_ON are true by default. Set one to false to show the attack working, then back to true.