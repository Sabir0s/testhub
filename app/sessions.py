import secrets
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text

from app.main import current_user, engine, teacher_only

router = APIRouter()


def student_only(user=Depends(current_user)):
    if user["role"] != "student":
        raise HTTPException(status_code=403, detail="Только для ученика")
    return user


# ======================= УЧИТЕЛЬ: запуск теста =======================
class SessionIn(BaseModel):
    test_id: int
    class_id: int
    duration_min: int = Field(60, ge=1, le=525600)
    due_at: datetime | None = None   # срок сдачи из календаря


def to_server_time(value: datetime) -> datetime:
    """Время из браузера (с часовым поясом) -> местное время сервера, как у NOW() в MySQL."""
    return value.astimezone().replace(tzinfo=None) if value.tzinfo else value


@router.post("/api/sessions", status_code=201)
def start_session(data: SessionIn, user=Depends(teacher_only)):
    params = {"test": data.test_id, "cls": data.class_id, "tid": user["id"]}
    with engine.begin() as conn:
        test = conn.execute(text(
            "SELECT id FROM tests WHERE id = :test AND teacher_id = :tid "
            "AND deleted_at IS NULL"), params).first()
        cls = conn.execute(text(
            "SELECT id FROM classes WHERE id = :cls AND teacher_id = :tid "
            "AND deleted_at IS NULL"), params).first()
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

        ends = to_server_time(data.due_at) if data.due_at else None
        if ends is None:
            ends = conn.execute(text("SELECT NOW()")).scalar() + timedelta(minutes=data.duration_min)
        elif ends <= conn.execute(text("SELECT NOW()")).scalar():
            raise HTTPException(status_code=400, detail="Срок сдачи уже прошёл, выберите дату позже")

        res = conn.execute(text(
            "INSERT INTO sessions (test_id, class_id, join_code, starts_at, ends_at, status) "
            "VALUES (:test, :cls, :code, NOW(), :ends, 'running')"),
            {**params, "code": code, "ends": ends})
        conn.execute(text("UPDATE tests SET status = 'active' WHERE id = :test"), params)

    return {"id": res.lastrowid, "join_code": code}


@router.get("/api/sessions/{session_id}")
def session_progress(session_id: int, user=Depends(teacher_only)):
    with engine.connect() as conn:
        session = conn.execute(text(
            "SELECT s.id, s.join_code, s.status, s.class_id, t.title "
            "FROM sessions s JOIN tests t ON t.id = s.test_id "
            "WHERE s.id = :id AND t.teacher_id = :tid "
            "AND s.deleted_at IS NULL AND t.deleted_at IS NULL"),
            {"id": session_id, "tid": user["id"]}).mappings().first()
        if session is None:
            raise HTTPException(status_code=404, detail="Сеанс не найден")

        students = conn.execute(text(
            "SELECT u.first_name, u.last_name, a.started_at, a.finished_at, a.score "
            "FROM users u LEFT JOIN attempts a "
            "ON a.student_id = u.id AND a.session_id = :id "
            "WHERE u.class_id = :cls AND u.role = 'student' AND u.deleted_at IS NULL "
            "ORDER BY u.last_name"),
            {"id": session_id, "cls": session["class_id"]}).mappings().all()

    return {**dict(session), "students": [dict(s) for s in students]}


# ======================= УЧЕНИК: прохождение теста =======================
class JoinIn(BaseModel):
    code: str


class AnswerIn(BaseModel):
    question_id: int
    option_id: int


def load_attempt(conn, attempt_id: int, student_id: int):
    """Попытка этого ученика + сколько секунд осталось."""
    attempt = conn.execute(text(
        "SELECT a.id, a.session_id, a.finished_at, s.test_id, t.title, "
        "LEAST(t.time_limit_min * 60 - TIMESTAMPDIFF(SECOND, a.started_at, NOW()), "
        "      TIMESTAMPDIFF(SECOND, NOW(), s.ends_at)) AS seconds_left "
        "FROM attempts a JOIN sessions s ON s.id = a.session_id "
        "JOIN tests t ON t.id = s.test_id "
        "WHERE a.id = :a AND a.student_id = :st "
        "AND s.deleted_at IS NULL AND t.deleted_at IS NULL"),
        {"a": attempt_id, "st": student_id}).mappings().first()
    if attempt is None:
        raise HTTPException(status_code=404, detail="Попытка не найдена")
    return attempt


def build_result(conn, attempt):
    """Балл и разбор: что выбрал ученик и как было правильно."""
    questions = conn.execute(text(
        "SELECT id, position, text, points, explanation FROM questions "
        "WHERE test_id = :t ORDER BY position"), {"t": attempt["test_id"]}).mappings().all()
    chosen = {r["question_id"]: r["option_id"] for r in conn.execute(text(
        "SELECT question_id, option_id FROM attempt_answers WHERE attempt_id = :a"),
        {"a": attempt["id"]}).mappings().all()}

    review, score, max_score = [], 0, 0
    for q in questions:
        options = conn.execute(text(
            "SELECT id, text, is_correct FROM answer_options "
            "WHERE question_id = :q ORDER BY id"), {"q": q["id"]}).mappings().all()
        picked = chosen.get(q["id"])
        correct = any(o["id"] == picked and o["is_correct"] for o in options)
        max_score += q["points"]
        if correct:
            score += q["points"]
        review.append({
            "question": q["text"], "points": q["points"], "explanation": q["explanation"],
            "is_correct": correct, "answered": picked is not None,
            "options": [{"text": o["text"], "is_correct": bool(o["is_correct"]),
                         "chosen": o["id"] == picked} for o in options],
        })
    return {"attempt_id": attempt["id"], "title": attempt["title"],
            "score": score, "max_score": max_score, "review": review}


@router.post("/api/student/join")
def join_test(data: JoinIn, user=Depends(student_only)):
    """Ученик вводит код: создаём попытку и отдаём вопросы (без правильных ответов)."""
    with engine.begin() as conn:
        s = conn.execute(text(
            "SELECT s.id, s.test_id, s.class_id, s.status, (s.ends_at < NOW()) AS expired, "
            "t.title, t.time_limit_min FROM sessions s JOIN tests t ON t.id = s.test_id "
            "JOIN classes c ON c.id = s.class_id "
            "WHERE s.join_code = :code AND s.deleted_at IS NULL AND t.deleted_at IS NULL "
            "AND c.deleted_at IS NULL"), {"code": data.code.replace(" ", "")}).mappings().first()
        if s is None or s["status"] != "running":
            raise HTTPException(status_code=404, detail="Неверный код или тест не запущен")
        if s["expired"]:
            raise HTTPException(status_code=400, detail="Время этого теста уже вышло")

        me = conn.execute(text("SELECT class_id FROM users WHERE id = :id"),
                          {"id": user["id"]}).first()
        if me is None or me.class_id != s["class_id"]:
            raise HTTPException(status_code=403, detail="Этот тест не для вашего класса")

        attempt = conn.execute(text(
            "SELECT id, finished_at FROM attempts WHERE session_id = :s AND student_id = :st"),
            {"s": s["id"], "st": user["id"]}).first()
        if attempt is not None and attempt.finished_at is not None:
            raise HTTPException(status_code=409, detail="Вы уже прошли этот тест")
        if attempt is None:
            res = conn.execute(text(
                "INSERT INTO attempts (session_id, student_id) VALUES (:s, :st)"),
                {"s": s["id"], "st": user["id"]})
            attempt_id = res.lastrowid
        else:
            attempt_id = attempt.id

        info = load_attempt(conn, attempt_id, user["id"])
        questions = conn.execute(text(
            "SELECT id, position, text, points FROM questions "
            "WHERE test_id = :t ORDER BY position"), {"t": s["test_id"]}).mappings().all()
        saved = {r["question_id"]: r["option_id"] for r in conn.execute(text(
            "SELECT question_id, option_id FROM attempt_answers WHERE attempt_id = :a"),
            {"a": attempt_id}).mappings().all()}

        result = []
        for q in questions:
            options = conn.execute(text(
                "SELECT id, text FROM answer_options WHERE question_id = :q ORDER BY id"),
                {"q": q["id"]}).mappings().all()
            result.append({**dict(q), "options": [dict(o) for o in options],
                           "selected_option_id": saved.get(q["id"])})

    return {"attempt_id": attempt_id, "title": s["title"],
            "seconds_left": max(int(info["seconds_left"]), 0), "questions": result}


@router.post("/api/attempts/{attempt_id}/answer")
def save_answer(attempt_id: int, data: AnswerIn, user=Depends(student_only)):
    with engine.begin() as conn:
        attempt = load_attempt(conn, attempt_id, user["id"])
        if attempt["finished_at"] is not None:
            raise HTTPException(status_code=409, detail="Тест уже завершён")
        if attempt["seconds_left"] <= 0:
            raise HTTPException(status_code=400, detail="Время вышло, завершите тест")

        valid = conn.execute(text(
            "SELECT o.id FROM answer_options o JOIN questions q ON q.id = o.question_id "
            "WHERE o.id = :o AND q.id = :q AND q.test_id = :t"),
            {"o": data.option_id, "q": data.question_id, "t": attempt["test_id"]}).first()
        if valid is None:
            raise HTTPException(status_code=400, detail="Такого вопроса или варианта нет в тесте")

        conn.execute(text(
            "INSERT INTO attempt_answers (attempt_id, question_id, option_id) "
            "VALUES (:a, :q, :o) ON DUPLICATE KEY UPDATE option_id = :o"),
            {"a": attempt_id, "q": data.question_id, "o": data.option_id})
    return {"saved": True}


@router.post("/api/attempts/{attempt_id}/finish")
def finish_attempt(attempt_id: int, user=Depends(student_only)):
    with engine.begin() as conn:
        attempt = load_attempt(conn, attempt_id, user["id"])
        result = build_result(conn, attempt)
        if attempt["finished_at"] is None:
            conn.execute(text(
                "UPDATE attempts SET finished_at = NOW(), score = :sc WHERE id = :a"),
                {"sc": result["score"], "a": attempt_id})
    return result


@router.get("/api/attempts/{attempt_id}/result")
def get_result(attempt_id: int, user=Depends(student_only)):
    with engine.connect() as conn:
        attempt = load_attempt(conn, attempt_id, user["id"])
        if attempt["finished_at"] is None:
            raise HTTPException(status_code=409, detail="Тест ещё не завершён")
        return build_result(conn, attempt)