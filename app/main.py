import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
from sqlalchemy import create_engine, text

load_dotenv()

engine = create_engine(os.getenv("DATABASE_URL"), pool_pre_ping=True)
JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret")

app = FastAPI(title="TestHub")
bearer = HTTPBearer()


class LoginData(BaseModel):
    login: str
    password: str
    role: str  # "teacher" или "student"


@app.get("/api/health")
def health():
    with engine.connect() as conn:
        teacher = conn.execute(
            text("SELECT first_name, last_name FROM users WHERE role = 'teacher' LIMIT 1")
        ).first()
    return {"status": "ok", "teacher": f"{teacher[0]} {teacher[1]}"}


@app.post("/api/auth/login")
def login(data: LoginData):
    with engine.connect() as conn:
        user = conn.execute(
            text("SELECT id, role, password_hash, first_name, last_name "
                 "FROM users WHERE email = :login AND role = :role"),
            {"login": data.login, "role": data.role},
        ).first()

    if user is None or not bcrypt.checkpw(data.password.encode(), user.password_hash.encode()):
        raise HTTPException(status_code=401, detail="Неверный логин или пароль")

    token = jwt.encode(
        {"sub": str(user.id), "role": user.role,
         "exp": datetime.now(timezone.utc) + timedelta(hours=12)},
        JWT_SECRET, algorithm="HS256",
    )
    return {"token": token, "role": user.role,
            "name": f"{user.first_name} {user.last_name}"}


def current_user(creds: HTTPAuthorizationCredentials = Depends(bearer)):
    try:
        payload = jwt.decode(creds.credentials, JWT_SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Недействительный токен")
    return {"id": int(payload["sub"]), "role": payload["role"]}


def teacher_only(user=Depends(current_user)):
    if user["role"] != "teacher":
        raise HTTPException(status_code=403, detail="Только для учителя")
    return user


@app.get("/api/tests")
def list_tests(status: str | None = None, search: str | None = None,
               user=Depends(teacher_only)):
    sql = """
        SELECT t.id, t.title, t.subject, t.grade, t.status,
               (SELECT COUNT(*) FROM questions q WHERE q.test_id = t.id) AS questions_count
        FROM tests t
        WHERE t.teacher_id = :tid
    """
    params = {"tid": user["id"]}
    if status:
        sql += " AND t.status = :status"
        params["status"] = status
    if search:
        sql += " AND t.title LIKE :search"
        params["search"] = f"%{search}%"
    sql += " ORDER BY t.updated_at DESC"

    with engine.connect() as conn:
        rows = conn.execute(text(sql), params).mappings().all()
    return [dict(r) for r in rows]