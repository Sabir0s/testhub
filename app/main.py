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

# Время в базе и в программе должно совпадать, иначе «сдать до» сдвинется
_offset = datetime.now().astimezone().strftime("%z")
connect_args = {"init_command": f"SET time_zone = '{_offset[:3]}:{_offset[3:]}'"}
if os.getenv("DB_SSL"):   # облачные базы (TiDB) принимают только защищённое соединение
    connect_args.update(ssl_ca=os.getenv("DB_SSL_CA", "/etc/ssl/certs/ca-certificates.crt"),
                        ssl_verify_cert=True, ssl_verify_identity=True)
engine = create_engine(os.getenv("DATABASE_URL"), pool_pre_ping=True, pool_recycle=240,
                       connect_args=connect_args)
JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret")
if os.getenv("RENDER") and JWT_SECRET in ("dev-secret", "change-me", ""):
    raise RuntimeError("На сервере нужно задать длинный секретный JWT_SECRET")

app = FastAPI(title="TestHub")


@app.on_event("startup")
def prepare_database():
    from app.migrate import migrate
    migrate(engine)
bearer = HTTPBearer()


# ---------- Модели данных ----------
class LoginData(BaseModel):
    login: str
    password: str
    role: str


class OptionIn(BaseModel):
    text: str
    is_correct: bool = False


class QuestionIn(BaseModel):
    text: str
    points: int = 1
    explanation: str | None = None
    options: list[OptionIn]


class TestIn(BaseModel):
    title: str
    subject: str | None = None
    grade: str | None = None
    description: str | None = None
    time_limit_min: int = 20
    max_attempts: int = 1
    status: str = "draft"
    questions: list[QuestionIn] = []


# ---------- Вход ----------
@app.get("/api/health")
def health():
    with engine.connect() as conn:
        conn.execute(text("SELECT 1"))
    return {"status": "ok"}


@app.post("/api/auth/login")
def login(data: LoginData):
    with engine.connect() as conn:
        user = conn.execute(
            text("SELECT id, role, password_hash, first_name, last_name "
                 "FROM users WHERE email = :login AND role = :role AND deleted_at IS NULL"),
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


# ---------- Защита ----------
def current_user(creds: HTTPAuthorizationCredentials = Depends(bearer)):
    try:
        payload = jwt.decode(creds.credentials, JWT_SECRET, algorithms=["HS256"])
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Недействительный токен")
    uid = int(payload["sub"])
    with engine.connect() as conn:
        row = conn.execute(text("SELECT role FROM users WHERE id = :i AND deleted_at IS NULL"),
                           {"i": uid}).first()
    if row is None:
        raise HTTPException(status_code=401, detail="Аккаунт удалён")
    return {"id": uid, "role": row.role}


def teacher_only(user=Depends(current_user)):
    if user["role"] != "teacher":
        raise HTTPException(status_code=403, detail="Только для учителя")
    return user


# ---------- Тесты учителя ----------
@app.get("/api/tests")
def list_tests(status: str | None = None, search: str | None = None,
               user=Depends(teacher_only)):
    sql = """
        SELECT t.id, t.title, t.subject, t.grade, t.status,
               (SELECT COUNT(*) FROM questions q WHERE q.test_id = t.id) AS questions_count
        FROM tests t
        WHERE t.teacher_id = :tid AND t.deleted_at IS NULL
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


def validate_test(data: TestIn):
    if data.status not in ("draft", "active"):
        raise HTTPException(status_code=400, detail="Статус: draft или active")
    for i, q in enumerate(data.questions, start=1):
        if len(q.options) < 2:
            raise HTTPException(status_code=400,
                                detail=f"Вопрос {i}: нужно минимум 2 варианта ответа")
        if sum(1 for o in q.options if o.is_correct) != 1:
            raise HTTPException(status_code=400,
                                detail=f"Вопрос {i}: должен быть ровно один верный ответ")


def save_questions(conn, test_id: int, questions: list[QuestionIn]):
    for pos, q in enumerate(questions, start=1):
        res = conn.execute(
            text("INSERT INTO questions (test_id, position, text, points, explanation) "
                 "VALUES (:t, :p, :text, :pts, :ex)"),
            {"t": test_id, "p": pos, "text": q.text, "pts": q.points, "ex": q.explanation},
        )
        qid = res.lastrowid
        for o in q.options:
            conn.execute(
                text("INSERT INTO answer_options (question_id, text, is_correct) "
                     "VALUES (:q, :text, :c)"),
                {"q": qid, "text": o.text, "c": o.is_correct},
            )


def load_questions(conn, test_id: int) -> list[dict]:
    result = []
    for q in conn.execute(text("SELECT id, text, points, explanation FROM questions "
                               "WHERE test_id = :t ORDER BY position"), {"t": test_id}).mappings().all():
        opts = conn.execute(text("SELECT text, is_correct FROM answer_options "
                                 "WHERE question_id = :q ORDER BY id"), {"q": q["id"]}).mappings().all()
        result.append({"text": q["text"], "points": q["points"], "explanation": q["explanation"],
                       "options": [{"text": o["text"], "is_correct": bool(o["is_correct"])} for o in opts]})
    return result


@app.post("/api/tests", status_code=201)
def create_test(data: TestIn, user=Depends(teacher_only)):
    validate_test(data)
    with engine.begin() as conn:
        res = conn.execute(
            text("INSERT INTO tests (teacher_id, title, subject, grade, description, "
                 "time_limit_min, max_attempts, status) "
                 "VALUES (:tid, :title, :subject, :grade, :descr, :tl, :ma, :st)"),
            {"tid": user["id"], "title": data.title, "subject": data.subject,
             "grade": data.grade, "descr": data.description,
             "tl": data.time_limit_min, "ma": data.max_attempts, "st": data.status},
        )
        test_id = res.lastrowid
        save_questions(conn, test_id, data.questions)
    return {"id": test_id, "questions_count": len(data.questions)}


@app.get("/api/tests/{test_id}")
def get_test(test_id: int, user=Depends(teacher_only)):
    with engine.connect() as conn:
        test = conn.execute(
            text("SELECT id, title, subject, grade, description, time_limit_min, "
                 "max_attempts, status FROM tests WHERE id = :id AND teacher_id = :tid "
                 "AND deleted_at IS NULL"),
            {"id": test_id, "tid": user["id"]},
        ).mappings().first()
        if test is None:
            raise HTTPException(status_code=404, detail="Тест не найден")

        questions = conn.execute(
            text("SELECT id, position, text, points, explanation FROM questions "
                 "WHERE test_id = :id ORDER BY position"),
            {"id": test_id},
        ).mappings().all()

        result = dict(test)
        result["questions"] = []
        for q in questions:
            opts = conn.execute(
                text("SELECT id, text, is_correct FROM answer_options "
                     "WHERE question_id = :q ORDER BY id"),
                {"q": q["id"]},
            ).mappings().all()
            item = dict(q)
            item["options"] = [{**dict(o), "is_correct": bool(o["is_correct"])} for o in opts]
            result["questions"].append(item)
    return result


@app.put("/api/tests/{test_id}")
def update_test(test_id: int, data: TestIn, user=Depends(teacher_only)):
    validate_test(data)
    with engine.begin() as conn:
        found = conn.execute(
            text("SELECT id FROM tests WHERE id = :id AND teacher_id = :tid AND deleted_at IS NULL"),
            {"id": test_id, "tid": user["id"]},
        ).first()
        if found is None:
            raise HTTPException(status_code=404, detail="Тест не найден")
        conn.execute(
            text("UPDATE tests SET title=:title, subject=:subject, grade=:grade, "
                 "description=:descr, time_limit_min=:tl, max_attempts=:ma, status=:st "
                 "WHERE id = :id"),
            {"id": test_id, "title": data.title, "subject": data.subject,
             "grade": data.grade, "descr": data.description,
             "tl": data.time_limit_min, "ma": data.max_attempts, "st": data.status},
        )
        # Вопросы переписываем только если они изменились: на старые ссылаются ответы учеников
        if load_questions(conn, test_id) != [q.model_dump() for q in data.questions]:
            taken = conn.execute(
                text("SELECT COUNT(*) FROM attempts a JOIN sessions s ON s.id = a.session_id "
                     "WHERE s.test_id = :id"), {"id": test_id}).scalar()
            if taken:
                raise HTTPException(status_code=409, detail="Этот тест уже проходили, вопросы менять нельзя. "
                                    "Удалите его запуски (и очистите корзину) или создайте новый тест.")
            conn.execute(text("DELETE FROM questions WHERE test_id = :id"), {"id": test_id})
            save_questions(conn, test_id, data.questions)
    return {"id": test_id, "questions_count": len(data.questions)}


# ---------- Запуск теста (код лежит в sessions.py) ----------
from app.sessions import router as sessions_router
app.include_router(sessions_router)

from app.journal import router as journal_router
app.include_router(journal_router)