import secrets

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import text

from app.extra import grade as rec_grade, student_only
from app.main import engine, teacher_only

router = APIRouter()

MAX_SQL = "(SELECT COALESCE(SUM(q.points), 0) FROM questions q WHERE q.test_id = t.id)"


# ======================= Сроки сдачи (календарь) =======================
class ScheduleIn(BaseModel):
    test_id: int
    class_id: int
    minutes: int  # через сколько минут от сейчас срок сдачи


@router.post("/api/sessions/schedule", status_code=201)
def schedule(d: ScheduleIn, user=Depends(teacher_only)):
    if not 1 <= d.minutes <= 129600:
        raise HTTPException(status_code=400, detail="Срок: от 1 минуты до 90 дней")
    p = {"t": d.test_id, "c": d.class_id, "u": user["id"]}
    with engine.begin() as conn:
        if conn.execute(text("SELECT id FROM tests WHERE id=:t AND teacher_id=:u"), p).first() is None \
                or conn.execute(text("SELECT id FROM classes WHERE id=:c AND teacher_id=:u"), p).first() is None:
            raise HTTPException(status_code=404, detail="Тест или класс не найден")
        if conn.execute(text("SELECT COUNT(*) FROM questions WHERE test_id=:t"), p).scalar() == 0:
            raise HTTPException(status_code=400, detail="В тесте нет вопросов")
        while True:
            code = str(secrets.randbelow(900000) + 100000)
            if conn.execute(text("SELECT id FROM sessions WHERE join_code=:c"), {"c": code}).first() is None:
                break
        res = conn.execute(text(
            "INSERT INTO sessions (test_id, class_id, join_code, starts_at, ends_at, status) "
            "VALUES (:t, :c, :code, NOW(), DATE_ADD(NOW(), INTERVAL :m MINUTE), 'running')"),
            {**p, "code": code, "m": d.minutes})
        conn.execute(text("UPDATE tests SET status='active' WHERE id=:t"), p)
    return {"id": res.lastrowid, "join_code": code}


@router.get("/api/teacher/sessions")
def teacher_sessions(user=Depends(teacher_only)):
    with engine.connect() as conn:
        rows = conn.execute(text(
            "SELECT s.id, s.test_id, t.title, s.join_code AS code, c.name AS class_name, "
            "TIMESTAMPDIFF(SECOND, NOW(), s.ends_at) AS seconds_left, "
            "(SELECT COUNT(*) FROM attempts a WHERE a.session_id = s.id AND a.finished_at IS NOT NULL) AS finished "
            "FROM sessions s JOIN tests t ON t.id = s.test_id JOIN classes c ON c.id = s.class_id "
            "WHERE t.teacher_id = :u ORDER BY s.id DESC"), {"u": user["id"]}).mappings().all()
    return [dict(r) for r in rows]


@router.get("/api/student/assigned")
def student_assigned(user=Depends(student_only)):
    with engine.connect() as conn:
        rows = conn.execute(text(
            "SELECT s.id, s.join_code AS code, t.title, t.subject, t.time_limit_min, "
            "TIMESTAMPDIFF(SECOND, NOW(), s.ends_at) AS seconds_left, "
            "(SELECT COUNT(*) FROM questions q WHERE q.test_id = t.id) AS questions_count "
            "FROM sessions s JOIN tests t ON t.id = s.test_id "
            "WHERE s.class_id = (SELECT class_id FROM users WHERE id = :u) "
            "AND s.status = 'running' AND s.ends_at > NOW() "
            "AND NOT EXISTS (SELECT 1 FROM attempts a WHERE a.session_id = s.id "
            "AND a.student_id = :u AND a.finished_at IS NOT NULL) ORDER BY s.ends_at"),
            {"u": user["id"]}).mappings().all()
    return [dict(r) for r in rows]


# ======================= Удаление =======================
def drop_session(conn, sid: int):
    conn.execute(text("DELETE FROM attempt_answers WHERE attempt_id IN "
                      "(SELECT id FROM attempts WHERE session_id = :s)"), {"s": sid})
    conn.execute(text("DELETE FROM attempts WHERE session_id = :s"), {"s": sid})
    conn.execute(text("DELETE FROM sessions WHERE id = :s"), {"s": sid})


@router.delete("/api/sessions/{session_id}")
def delete_session(session_id: int, user=Depends(teacher_only)):
    with engine.begin() as conn:
        if conn.execute(text("SELECT s.id FROM sessions s JOIN tests t ON t.id = s.test_id "
                             "WHERE s.id = :s AND t.teacher_id = :u"),
                        {"s": session_id, "u": user["id"]}).first() is None:
            raise HTTPException(status_code=404, detail="Сеанс не найден")
        drop_session(conn, session_id)
    return {"deleted": True}


@router.delete("/api/tests/{test_id}")
def delete_test(test_id: int, user=Depends(teacher_only)):
    p = {"t": test_id}
    with engine.begin() as conn:
        if conn.execute(text("SELECT id FROM tests WHERE id = :t AND teacher_id = :u"),
                        {"t": test_id, "u": user["id"]}).first() is None:
            raise HTTPException(status_code=404, detail="Тест не найден")
        for r in conn.execute(text("SELECT id FROM sessions WHERE test_id = :t"), p).all():
            drop_session(conn, r.id)
        conn.execute(text("DELETE FROM grades WHERE test_id = :t"), p)
        conn.execute(text("UPDATE materials SET test_id = NULL WHERE test_id = :t"), p)
        conn.execute(text("DELETE FROM answer_options WHERE question_id IN "
                          "(SELECT id FROM questions WHERE test_id = :t)"), p)
        conn.execute(text("DELETE FROM questions WHERE test_id = :t"), p)
        conn.execute(text("DELETE FROM tests WHERE id = :t"), p)
    return {"deleted": True}


@router.delete("/api/classes/{class_id}")
def delete_class(class_id: int, user=Depends(teacher_only)):
    p = {"c": class_id}
    with engine.begin() as conn:
        if conn.execute(text("SELECT id FROM classes WHERE id = :c AND teacher_id = :u"),
                        {"c": class_id, "u": user["id"]}).first() is None:
            raise HTTPException(status_code=404, detail="Класс не найден")
        for r in conn.execute(text("SELECT id FROM sessions WHERE class_id = :c"), p).all():
            drop_session(conn, r.id)
        conn.execute(text("UPDATE users SET class_id = NULL WHERE class_id = :c"), p)
        conn.execute(text("DELETE FROM classes WHERE id = :c"), p)
    return {"deleted": True}


@router.delete("/api/students/{student_id}")
def delete_student(student_id: int, user=Depends(teacher_only)):
    p = {"s": student_id}
    with engine.begin() as conn:
        if conn.execute(text(
                "SELECT u.id FROM users u JOIN classes c ON c.id = u.class_id "
                "WHERE u.id = :s AND u.role = 'student' AND c.teacher_id = :t"),
                {"s": student_id, "t": user["id"]}).first() is None:
            raise HTTPException(status_code=404, detail="Ученик не найден в ваших классах")
        conn.execute(text("DELETE FROM attempt_answers WHERE attempt_id IN "
                          "(SELECT id FROM attempts WHERE student_id = :s)"), p)
        conn.execute(text("DELETE FROM attempts WHERE student_id = :s"), p)
        conn.execute(text("DELETE FROM grades WHERE student_id = :s"), p)
        conn.execute(text("DELETE FROM users WHERE id = :s"), p)
    return {"deleted": True}


# ======================= Журнал =======================
@router.get("/api/journal")
def journal(class_id: int, user=Depends(teacher_only)):
    p = {"c": class_id, "u": user["id"]}
    with engine.connect() as conn:
        cls = conn.execute(text("SELECT id, name, school FROM classes WHERE id = :c AND teacher_id = :u"),
                           p).mappings().first()
        if cls is None:
            raise HTTPException(status_code=404, detail="Класс не найден")
        students = conn.execute(text(
            "SELECT id, first_name, last_name FROM users WHERE class_id = :c AND role = 'student' "
            "ORDER BY last_name, first_name"), p).mappings().all()
        tests = conn.execute(text(
            "SELECT t.id, t.title, t.subject, MIN(s.starts_at) AS first_date, "
            "(MAX(s.ends_at) < NOW()) AS closed, " + MAX_SQL + " AS max_score "
            "FROM tests t JOIN sessions s ON s.test_id = t.id "
            "WHERE s.class_id = :c AND t.teacher_id = :u GROUP BY t.id, t.title, t.subject ORDER BY first_date, t.id"),
            p).mappings().all()
        scores = {(r.student_id, r.test_id): r.score for r in conn.execute(text(
            "SELECT a.student_id, s.test_id, MAX(a.score) AS score FROM attempts a "
            "JOIN sessions s ON s.id = a.session_id WHERE s.class_id = :c AND a.finished_at IS NOT NULL "
            "GROUP BY a.student_id, s.test_id"), p)}
        grades = {(r.student_id, r.test_id): r.grade for r in conn.execute(text(
            "SELECT g.student_id, g.test_id, g.grade FROM grades g "
            "JOIN users u ON u.id = g.student_id WHERE u.class_id = :c"), p)}

    out = []
    for s in students:
        cells = {}
        for t in tests:
            sc = scores.get((s["id"], t["id"]))
            mx = int(t["max_score"] or 0)
            cells[str(t["id"])] = {
                "score": None if sc is None else int(sc), "max": mx,
                "rec": None if sc is None else rec_grade(int(sc), mx),
                "grade": grades.get((s["id"], t["id"])),
                "absent": bool(t["closed"]) and sc is None and grades.get((s["id"], t["id"])) is None}
        out.append({**dict(s), "cells": cells})
    return {"class": dict(cls), "tests": [{**dict(t), "max_score": int(t["max_score"] or 0)} for t in tests],
            "students": out}


class GradeIn(BaseModel):
    student_id: int
    test_id: int
    grade: int | None = None


@router.put("/api/journal/grade")
def set_grade(d: GradeIn, user=Depends(teacher_only)):
    if d.grade is not None and not 1 <= d.grade <= 5:
        raise HTTPException(status_code=400, detail="Оценка от 1 до 5")
    with engine.begin() as conn:
        if conn.execute(text("SELECT u.id FROM users u JOIN classes c ON c.id = u.class_id "
                             "WHERE u.id = :s AND c.teacher_id = :t"),
                        {"s": d.student_id, "t": user["id"]}).first() is None \
                or conn.execute(text("SELECT id FROM tests WHERE id = :x AND teacher_id = :t"),
                                {"x": d.test_id, "t": user["id"]}).first() is None:
            raise HTTPException(status_code=404, detail="Ученик или тест не найден")
        if d.grade is None:
            conn.execute(text("DELETE FROM grades WHERE student_id = :s AND test_id = :x"),
                         {"s": d.student_id, "x": d.test_id})
        else:
            conn.execute(text(
                "INSERT INTO grades (student_id, test_id, grade) VALUES (:s, :x, :g) "
                "ON DUPLICATE KEY UPDATE grade = :g"), {"s": d.student_id, "x": d.test_id, "g": d.grade})
    return {"ok": True}


@router.get("/api/student/journal")
def student_journal(user=Depends(student_only)):
    p = {"u": user["id"]}
    with engine.connect() as conn:
        rows = conn.execute(text(
            "SELECT t.id AS test_id, t.title, MAX(a.score) AS score, MAX(a.finished_at) AS finished_at, "
            "MAX(a.id) AS attempt_id, " + MAX_SQL + " AS max_score "
            "FROM attempts a JOIN sessions s ON s.id = a.session_id JOIN tests t ON t.id = s.test_id "
            "WHERE a.student_id = :u AND a.finished_at IS NOT NULL GROUP BY t.id, t.title "
            "ORDER BY finished_at DESC"), p).mappings().all()
        grades = {r.test_id: r.grade for r in conn.execute(
            text("SELECT test_id, grade FROM grades WHERE student_id = :u"), p)}
    items = []
    for r in rows:
        sc, mx = int(r["score"] or 0), int(r["max_score"] or 0)
        items.append({**dict(r), "score": sc, "max_score": mx,
                      "rec": rec_grade(sc, mx), "grade": grades.get(r["test_id"])})
    given = [i["grade"] for i in items if i["grade"]]
    return {"items": items,
            "total_score": sum(i["score"] for i in items),
            "total_max": sum(i["max_score"] for i in items),
            "avg_grade": round(sum(given) / len(given), 1) if given else None,
            "avg_rec": round(sum(i["rec"] for i in items) / len(items), 1) if items else None}