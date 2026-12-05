import secrets

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text

from app.main import engine, teacher_only

router = APIRouter()


class SessionIn(BaseModel):
    test_id: int
    class_id: int
    duration_min: int = Field(60, ge=1, le=1440)


@router.post("/api/sessions", status_code=201)
def start_session(data: SessionIn, user=Depends(teacher_only)):
    params = {"test": data.test_id, "cls": data.class_id, "tid": user["id"]}
    with engine.begin() as conn:
        test = conn.execute(text(
            "SELECT id FROM tests WHERE id = :test AND teacher_id = :tid"), params).first()
        cls = conn.execute(text(
            "SELECT id FROM classes WHERE id = :cls AND teacher_id = :tid"), params).first()
        if test is None or cls is None:
            raise HTTPException(status_code=404, detail="Тест или класс не найден")

        count = conn.execute(text(
            "SELECT COUNT(*) FROM questions WHERE test_id = :test"), params).scalar()
        if count == 0:
            raise HTTPException(status_code=400, detail="В тесте нет вопросов")

        while True:
            code = str(secrets.randbelow(900000) + 100000)
            busy = conn.execute(text(
                "SELECT id FROM sessions WHERE join_code = :code"), {"code": code}).first()
            if busy is None:
                break

        res = conn.execute(text(
            "INSERT INTO sessions (test_id, class_id, join_code, starts_at, ends_at, status) "
            "VALUES (:test, :cls, :code, NOW(), "
            "DATE_ADD(NOW(), INTERVAL :minutes MINUTE), 'running')"),
            {**params, "code": code, "minutes": data.duration_min})
        conn.execute(text("UPDATE tests SET status = 'active' WHERE id = :test"), params)

    return {"id": res.lastrowid, "join_code": code}


@router.get("/api/sessions/{session_id}")
def session_progress(session_id: int, user=Depends(teacher_only)):
    with engine.connect() as conn:
        session = conn.execute(text(
            "SELECT s.id, s.join_code, s.status, s.class_id, t.title "
            "FROM sessions s JOIN tests t ON t.id = s.test_id "
            "WHERE s.id = :id AND t.teacher_id = :tid"),
            {"id": session_id, "tid": user["id"]}).mappings().first()
        if session is None:
            raise HTTPException(status_code=404, detail="Сеанс не найден")

        students = conn.execute(text(
            "SELECT u.first_name, u.last_name, a.started_at, a.finished_at, a.score "
            "FROM users u LEFT JOIN attempts a "
            "ON a.student_id = u.id AND a.session_id = :id "
            "WHERE u.class_id = :cls AND u.role = 'student' "
            "ORDER BY u.last_name"),
            {"id": session_id, "cls": session["class_id"]}).mappings().all()

    return {**dict(session), "students": [dict(s) for s in students]}