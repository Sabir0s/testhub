"""Журнал, оценки, ученики и корзина."""
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text

from app.main import current_user, engine, teacher_only
from app.sessions import build_result, student_only, to_server_time

router = APIRouter()

MAX_SCORE = "(SELECT COALESCE(SUM(q.points), 0) FROM questions q WHERE q.test_id = t.id)"


def recommended(score: int, max_score: int) -> int:
    """Рекомендуемая оценка по проценту правильных ответов."""
    p = score / max_score * 100 if max_score else 0
    return 5 if p >= 85 else 4 if p >= 65 else 3 if p >= 50 else 2


def aware(value: datetime | None) -> str | None:
    """Отдаём время с часовым поясом, чтобы браузер показал его правильно."""
    return value.astimezone().isoformat() if value else None


def close_expired(conn):
    """Если ученик закрыл вкладку и время вышло, засчитываем то, что он успел ответить."""
    rows = conn.execute(text(
        "SELECT a.id, s.test_id, t.title FROM attempts a "
        "JOIN sessions s ON s.id = a.session_id JOIN tests t ON t.id = s.test_id "
        "WHERE a.finished_at IS NULL AND (s.ends_at < NOW() "
        "OR TIMESTAMPDIFF(SECOND, a.started_at, NOW()) > t.time_limit_min * 60 + 30)")).mappings().all()
    for a in rows:
        conn.execute(text("UPDATE attempts SET finished_at = NOW(), score = :s WHERE id = :a"),
                     {"s": build_result(conn, a)["score"], "a": a["id"]})


def class_sessions(conn, class_id: int):
    return conn.execute(text(
        f"SELECT s.id, s.join_code, s.starts_at, s.ends_at, (s.ends_at < NOW()) AS expired, "
        f"t.title, {MAX_SCORE} AS max_score FROM sessions s JOIN tests t ON t.id = s.test_id "
        "WHERE s.class_id = :c AND s.deleted_at IS NULL AND t.deleted_at IS NULL "
        "ORDER BY s.starts_at, s.id"), {"c": class_id}).mappings().all()


def student_row(conn, sessions, class_id: int, student_id: int) -> dict:
    """Строка журнала одного ученика: клетки по тестам и итоги."""
    attempts = {r["session_id"]: r for r in conn.execute(text(
        "SELECT id, session_id, score, started_at, finished_at FROM attempts WHERE student_id = :s"),
        {"s": student_id}).mappings().all()}
    grades = {r.session_id: r.grade for r in conn.execute(text(
        "SELECT session_id, grade FROM session_grades WHERE student_id = :s"), {"s": student_id})}
    cells, total, total_max, given = {}, 0, 0, []
    for s in sessions:
        a = attempts.get(s["id"])
        done = a is not None and a["finished_at"] is not None
        score = int(a["score"] or 0) if done else None
        max_score = int(s["max_score"])
        status = "done" if done else "missed" if s["expired"] else "going" if a else "waiting"
        if status in ("done", "missed"):
            total += score or 0
            total_max += max_score
        mark = grades.get(s["id"])
        if mark is not None:
            given.append(mark)
        cells[s["id"]] = {
            "status": status, "score": score, "max_score": max_score, "grade": mark,
            "attempt_id": a["id"] if done else None,
            "recommended": recommended(score or 0, max_score) if status in ("done", "missed") else None,
        }
    avg = sum(given) / len(given) if given else None
    final = conn.execute(text(
        "SELECT grade FROM final_grades WHERE class_id = :c AND student_id = :s"),
        {"c": class_id, "s": student_id}).scalar()
    return {"cells": cells, "total": total, "total_max": total_max,
            "average": round(avg, 2) if avg is not None else None,
            "final": final, "final_recommended": int(avg + 0.5) if avg is not None else None}


def columns(sessions):
    return [{"id": s["id"], "title": s["title"], "code": s["join_code"],
             "max_score": int(s["max_score"]), "expired": bool(s["expired"]),
             "starts_at": aware(s["starts_at"]), "ends_at": aware(s["ends_at"])} for s in sessions]


def my_class(conn, class_id: int, teacher_id: int):
    row = conn.execute(text(
        "SELECT id, name, school, invite_code FROM classes "
        "WHERE id = :c AND teacher_id = :t AND deleted_at IS NULL"),
        {"c": class_id, "t": teacher_id}).mappings().first()
    if row is None:
        raise HTTPException(status_code=404, detail="Класс не найден")
    return row


# ======================= Журнал =======================
@router.get("/api/journal/{class_id}")
def journal(class_id: int, user=Depends(teacher_only)):
    with engine.begin() as conn:
        cls = my_class(conn, class_id, user["id"])
        close_expired(conn)
        sessions = class_sessions(conn, class_id)
        students = conn.execute(text(
            "SELECT id, first_name, last_name, email FROM users "
            "WHERE class_id = :c AND role = 'student' AND deleted_at IS NULL "
            "ORDER BY last_name, first_name"), {"c": class_id}).mappings().all()
        rows = [{**dict(u), **student_row(conn, sessions, class_id, u["id"])} for u in students]
    return {"class": dict(cls), "sessions": columns(sessions), "students": rows}


class GradeIn(BaseModel):
    session_id: int
    student_id: int
    grade: int | None = Field(None, ge=2, le=5)


@router.put("/api/journal/grade")
def set_grade(d: GradeIn, user=Depends(teacher_only)):
    p = {"s": d.session_id, "u": d.student_id, "t": user["id"], "g": d.grade}
    with engine.begin() as conn:
        found = conn.execute(text(
            "SELECT s.id FROM sessions s JOIN classes c ON c.id = s.class_id "
            "JOIN users u ON u.class_id = c.id "
            "WHERE s.id = :s AND u.id = :u AND c.teacher_id = :t AND s.deleted_at IS NULL"), p).first()
        if found is None:
            raise HTTPException(status_code=404, detail="Ученик или тест не найден")
        if d.grade is None:
            conn.execute(text("DELETE FROM session_grades WHERE session_id = :s AND student_id = :u"), p)
        else:
            conn.execute(text("INSERT INTO session_grades (session_id, student_id, grade) VALUES (:s, :u, :g) "
                              "ON DUPLICATE KEY UPDATE grade = :g"), p)
    return {"ok": True}


class FinalIn(BaseModel):
    class_id: int
    student_id: int
    grade: int | None = Field(None, ge=2, le=5)


@router.put("/api/journal/final")
def set_final(d: FinalIn, user=Depends(teacher_only)):
    p = {"c": d.class_id, "u": d.student_id, "g": d.grade}
    with engine.begin() as conn:
        my_class(conn, d.class_id, user["id"])
        if conn.execute(text("SELECT id FROM users WHERE id = :u AND class_id = :c"), p).first() is None:
            raise HTTPException(status_code=404, detail="Ученик не найден")
        if d.grade is None:
            conn.execute(text("DELETE FROM final_grades WHERE class_id = :c AND student_id = :u"), p)
        else:
            conn.execute(text("INSERT INTO final_grades (class_id, student_id, grade) VALUES (:c, :u, :g) "
                              "ON DUPLICATE KEY UPDATE grade = :g"), p)
    return {"ok": True}


@router.get("/api/student/journal")
def student_journal(user=Depends(student_only)):
    with engine.begin() as conn:
        cls = conn.execute(text(
            "SELECT c.id, c.name, c.school FROM users u JOIN classes c ON c.id = u.class_id "
            "WHERE u.id = :u AND c.deleted_at IS NULL"), {"u": user["id"]}).mappings().first()
        if cls is None:
            return {"class": None, "sessions": []}
        close_expired(conn)
        sessions = class_sessions(conn, cls["id"])
        row = student_row(conn, sessions, cls["id"], user["id"])
    return {"class": dict(cls), "sessions": columns(sessions), **row}


class CodeIn(BaseModel):
    code: str


@router.post("/api/student/class")
def join_class(d: CodeIn, user=Depends(student_only)):
    """Ученик без класса (или переведённый) вводит код класса."""
    with engine.begin() as conn:
        cls = conn.execute(text("SELECT id FROM classes WHERE invite_code = :c AND deleted_at IS NULL"),
                           {"c": d.code.strip().upper()}).first()
        if cls is None:
            raise HTTPException(status_code=400, detail="Неверный код класса")
        conn.execute(text("UPDATE users SET class_id = :c WHERE id = :u"), {"c": cls.id, "u": user["id"]})
    return {"ok": True}


# ======================= Запуски учителя =======================
@router.get("/api/sessions")
def my_sessions(user=Depends(teacher_only)):
    with engine.connect() as conn:
        rows = conn.execute(text(
            "SELECT s.id, s.join_code, s.ends_at, (s.ends_at < NOW()) AS expired, t.title, "
            "c.name AS class_name FROM sessions s JOIN tests t ON t.id = s.test_id "
            "JOIN classes c ON c.id = s.class_id WHERE t.teacher_id = :t AND s.deleted_at IS NULL "
            "AND t.deleted_at IS NULL AND c.deleted_at IS NULL ORDER BY s.starts_at DESC, s.id DESC"),
            {"t": user["id"]}).mappings().all()
    return [{**dict(r), "ends_at": aware(r["ends_at"]), "expired": bool(r["expired"])} for r in rows]


class DueIn(BaseModel):
    due_at: datetime


@router.put("/api/sessions/{session_id}/due")
def change_due(session_id: int, d: DueIn, user=Depends(teacher_only)):
    with engine.begin() as conn:
        check_owner(conn, "session", session_id, user["id"])
        conn.execute(text("UPDATE sessions SET ends_at = :e, status = 'running' WHERE id = :i"),
                     {"e": to_server_time(d.due_at), "i": session_id})
    return {"ok": True}


# ======================= Корзина =======================
# вид: (таблица, как проверить, что запись принадлежит этому учителю, как назвать в корзине)
KINDS = {
    "test": ("tests", "x.teacher_id = :t", "x.title"),
    "session": ("sessions", "x.test_id IN (SELECT id FROM tests WHERE teacher_id = :t)",
                "CONCAT((SELECT title FROM tests WHERE id = x.test_id), ' · ', "
                "(SELECT name FROM classes WHERE id = x.class_id), ' · код ', x.join_code)"),
    "material": ("materials", "x.teacher_id = :t", "x.title"),
    "class": ("classes", "x.teacher_id = :t", "x.name"),
    "student": ("users", "x.role = 'student' AND x.class_id IN (SELECT id FROM classes WHERE teacher_id = :t)",
                "CONCAT(x.last_name, ' ', x.first_name)"),
}


def check_owner(conn, kind: str, item_id: int, teacher_id: int):
    if kind not in KINDS:
        raise HTTPException(status_code=404, detail="Неизвестный тип")
    table, own, _ = KINDS[kind]
    row = conn.execute(text(f"SELECT x.deleted_at FROM {table} x WHERE x.id = :i AND {own}"),
                       {"i": item_id, "t": teacher_id}).first()
    if row is None:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    return row


@router.get("/api/trash")
def trash(user=Depends(teacher_only)):
    items = []
    with engine.connect() as conn:
        for kind, (table, own, name) in KINDS.items():
            for r in conn.execute(text(
                    f"SELECT x.id, {name} AS name, x.deleted_at FROM {table} x "
                    f"WHERE x.deleted_at IS NOT NULL AND {own}"), {"t": user["id"]}).mappings().all():
                items.append({"kind": kind, "id": r["id"], "name": r["name"],
                              "deleted_at": aware(r["deleted_at"])})
    return sorted(items, key=lambda x: x["deleted_at"], reverse=True)


@router.delete("/api/trash/{kind}/{item_id}")
def purge(kind: str, item_id: int, user=Depends(teacher_only)):
    """Удалить навсегда (только то, что уже лежит в корзине)."""
    with engine.begin() as conn:
        if check_owner(conn, kind, item_id, user["id"]).deleted_at is None:
            raise HTTPException(status_code=400, detail="Сначала переместите в корзину")
        p = {"i": item_id}

        def run(sql):
            conn.execute(text(sql), p)

        if kind in ("test", "session", "class"):
            column = {"test": "test_id", "session": "id", "class": "class_id"}[kind]
            run(f"DELETE FROM attempts WHERE session_id IN (SELECT id FROM sessions WHERE {column} = :i)")
            run(f"DELETE FROM sessions WHERE {column} = :i")
        if kind == "class":
            run("UPDATE users SET class_id = NULL WHERE class_id = :i")   # аккаунты учеников остаются
        if kind == "student":
            run("DELETE FROM attempts WHERE student_id = :i")
        if kind != "session":
            run(f"DELETE FROM {KINDS[kind][0]} WHERE id = :i")
    return {"deleted": True}


@router.post("/api/trash/{kind}/{item_id}/restore")
def restore(kind: str, item_id: int, user=Depends(teacher_only)):
    with engine.begin() as conn:
        check_owner(conn, kind, item_id, user["id"])
        conn.execute(text(f"UPDATE {KINDS[kind][0]} SET deleted_at = NULL WHERE id = :i"), {"i": item_id})
    return {"restored": True}


@router.delete("/api/{kind}s/{item_id}")
def to_trash(kind: str, item_id: int, user=Depends(teacher_only)):
    """Переместить в корзину: tests, sessions, materials, students, classes."""
    kind = "class" if kind == "classe" else kind      # /api/classes/5
    with engine.begin() as conn:
        check_owner(conn, kind, item_id, user["id"])
        conn.execute(text(f"UPDATE {KINDS[kind][0]} SET deleted_at = NOW() WHERE id = :i"), {"i": item_id})
    return {"deleted": True}