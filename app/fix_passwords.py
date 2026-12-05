import os
import bcrypt
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL"))

def make_hash(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

with engine.begin() as conn:
    conn.execute(text("UPDATE users SET password_hash = :h WHERE role = 'teacher'"),
                 {"h": make_hash("teacher123")})
    conn.execute(text("UPDATE users SET password_hash = :h WHERE role = 'student'"),
                 {"h": make_hash("student123")})
print("Пароли обновлены")