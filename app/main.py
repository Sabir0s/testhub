import os
from dotenv import load_dotenv
from fastapi import FastAPI
from sqlalchemy import create_engine, text

load_dotenv()

engine = create_engine(os.getenv("DATABASE_URL"), pool_pre_ping=True)

app = FastAPI(title="TestHub")


@app.get("/api/health")
def health():
    with engine.connect() as conn:
        teacher = conn.execute(
            text("SELECT first_name, last_name FROM users WHERE role = 'teacher' LIMIT 1")
        ).first()
    return {"status": "ok", "teacher": f"{teacher[0]} {teacher[1]}"}