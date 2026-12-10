import secrets
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import text

from app.main import JWT_SECRET, current_user, engine, teacher_only

router = APIRouter()


def student_only(user=Depends(current_user)):
    if user["role"] != "student":
        raise HTTPException(status_code=403, detail="Только для ученика")
    return user


def make_token(user_id: int, role: str) -> str:
    return jwt.encode(
        {"sub": str(user_id), "role": role,
         "exp": datetime.now(timezone.utc) + timedelta(hours=12)},
        JWT_SECRET, algorithm="HS256",
    )


def new_code(conn) -> str:
    while True:
        code = secrets.token_hex(3).upper()
        if conn.execute(text("SELECT id FROM classes WHERE invite_code = :c"),
                        {"c": code}).first() is None:
            return code


def grade(score: int, max_score: int) -> int:
    if max_score <= 0:
        return 2
    p = score / max_score * 100
    return 5 if p >= 85 else 4 if p >= 65 else 3 if p >= 50 else 2


# ======================= Регистрация =======================
class RegisterIn(BaseModel):
    role: str
    login: str
    password: str
    first_name: str
    last_name: str
    school: str | None = None
    class_name: str | None = None
    invite_code: str | None = None


@router.post("/api/auth/register", status_code=201)
def register(d: RegisterIn):
    if d.role not in ("teacher", "student"):
        raise HTTPException(status_code=400, detail="Неверная роль")
    login = d.login.strip()
    if len(login) < 3:
        raise HTTPException(status_code=400, detail="Логин или почта: минимум 3 символа")
    if len(d.password) < 6:
        raise HTTPException(status_code=400, detail="Пароль: минимум 6 символов")
    if not d.first_name.strip() or not d.last_name.strip():
        raise HTTPException(status_code=400, detail="Введите имя и фамилию")

    pw_hash = bcrypt.hashpw(d.password.encode(), bcrypt.gensalt()).decode()
    with engine.begin() as conn:
        if conn.execute(text("SELECT id FROM users WHERE email = :e"), {"e": login}).first():
            raise HTTPException(status_code=409, detail="Такой логин или почта уже заняты")

        class_id = None
        if d.role == "student":
            row = conn.execute(text("SELECT id FROM classes WHERE invite_code = :c"),
                               {"c": (d.invite_code or "").strip().upper()}).first()
            if row is None:
                raise HTTPException(status_code=400, detail="Неверный код класса")
            class_id = row.id

        res = conn.execute(text(
            "INSERT INTO users (role, email, password_hash, first_name, last_name, class_id) "
            "VALUES (:r, :e, :p, :f, :l, :c)"),
            {"r": d.role, "e": login, "p": pw_hash, "f": d.first_name.strip(),
             "l": d.last_name.strip(), "c": class_id})
        uid = res.lastrowid

        if d.role == "teacher":
            conn.execute(text(
                "INSERT INTO classes (name, school, teacher_id, invite_code) "
                "VALUES (:n, :s, :t, :c)"),
                {"n": (d.class_name or "").strip() or "Мой класс",
                 "s": (d.school or "").strip() or None, "t": uid, "c": new_code(conn)})

    return {"token": make_token(uid, d.role), "role": d.role,
            "name": f"{d.first_name.strip()} {d.last_name.strip()}"}


# ======================= Профиль =======================
@router.get("/api/me")
def me(user=Depends(current_user)):
    with engine.connect() as conn:
        u = conn.execute(text(
            "SELECT id, role, email, first_name, last_name, avatar, class_id "
            "FROM users WHERE id = :i"), {"i": user["id"]}).mappings().first()
        if u is None:
            raise HTTPException(status_code=404, detail="Пользователь не найден")
        out = dict(u)
        if u["role"] == "teacher":
            out["classes"] = [dict(r) for r in conn.execute(text(
                "SELECT id, name, school, invite_code FROM classes "
                "WHERE teacher_id = :i ORDER BY id"), {"i": u["id"]}).mappings().all()]
        else:
            c = conn.execute(text(
                "SELECT name, school FROM classes WHERE id = :c"),
                {"c": u["class_id"]}).mappings().first()
            out["class_name"] = c["name"] if c else None
            out["school"] = c["school"] if c else None
    return out


class ProfileIn(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    avatar: str | None = None
    old_password: str | None = None
    new_password: str | None = None


@router.put("/api/me")
def update_me(d: ProfileIn, user=Depends(current_user)):
    sets, params = [], {"i": user["id"]}
    if d.first_name is not None:
        if not d.first_name.strip():
            raise HTTPException(status_code=400, detail="Имя не может быть пустым")
        sets.append("first_name = :fn")
        params["fn"] = d.first_name.strip()
    if d.last_name is not None:
        if not d.last_name.strip():
            raise HTTPException(status_code=400, detail="Фамилия не может быть пустой")
        sets.append("last_name = :ln")
        params["ln"] = d.last_name.strip()
    if d.avatar is not None:
        if d.avatar == "":
            params["av"] = None
        elif d.avatar.startswith("data:image/") and len(d.avatar) < 500_000:
            params["av"] = d.avatar
        else:
            raise HTTPException(status_code=400, detail="Фото не подходит (нужна картинка до ~300 КБ)")
        sets.append("avatar = :av")

    with engine.begin() as conn:
        if d.new_password:
            if len(d.new_password) < 6:
                raise HTTPException(status_code=400, detail="Новый пароль: минимум 6 символов")
            row = conn.execute(text("SELECT password_hash FROM users WHERE id = :i"),
                               {"i": user["id"]}).first()
            if not d.old_password or not bcrypt.checkpw(d.old_password.encode(),
                                                       row.password_hash.encode()):
                raise HTTPException(status_code=400, detail="Текущий пароль неверный")
            sets.append("password_hash = :ph")
            params["ph"] = bcrypt.hashpw(d.new_password.encode(), bcrypt.gensalt()).decode()
        if sets:
            conn.execute(text("UPDATE users SET " + ", ".join(sets) + " WHERE id = :i"), params)
    return {"ok": True}


class ClassIn(BaseModel):
    name: str
    school: str | None = None


@router.post("/api/classes", status_code=201)
def add_class(d: ClassIn, user=Depends(teacher_only)):
    if not d.name.strip():
        raise HTTPException(status_code=400, detail="Введите название класса")
    with engine.begin() as conn:
        code = new_code(conn)
        res = conn.execute(text(
            "INSERT INTO classes (name, school, teacher_id, invite_code) VALUES (:n, :s, :t, :c)"),
            {"n": d.name.strip(), "s": d.school, "t": user["id"], "c": code})
    return {"id": res.lastrowid, "invite_code": code}


# ======================= Результаты и оценки =======================
RESULT_SQL = (
    "SELECT a.id AS attempt_id, a.student_id, u.first_name, u.last_name, "
    "t.id AS test_id, t.title, a.score, a.finished_at, "
    "(SELECT COALESCE(SUM(q.points), 0) FROM questions q WHERE q.test_id = t.id) AS max_score "
    "FROM attempts a JOIN sessions s ON s.id = a.session_id "
    "JOIN tests t ON t.id = s.test_id JOIN users u ON u.id = a.student_id "
    "WHERE a.finished_at IS NOT NULL AND "
)


def with_grade(rows):
    out = []
    for r in rows:
        d = dict(r)
        d["score"] = int(d["score"] or 0)
        d["max_score"] = int(d["max_score"] or 0)
        d["grade"] = grade(d["score"], d["max_score"])
        out.append(d)
    return out


@router.get("/api/teacher/results")
def teacher_results(user=Depends(teacher_only)):
    with engine.connect() as conn:
        rows = conn.execute(text(RESULT_SQL + "t.teacher_id = :i ORDER BY a.finished_at DESC"),
                            {"i": user["id"]}).mappings().all()
    return with_grade(rows)


@router.get("/api/student/results")
def student_results(user=Depends(student_only)):
    with engine.connect() as conn:
        rows = conn.execute(text(RESULT_SQL + "a.student_id = :i ORDER BY a.finished_at DESC"),
                            {"i": user["id"]}).mappings().all()
    return with_grade(rows)


# ======================= Материалы для подготовки =======================
class MaterialIn(BaseModel):
    title: str
    kind: str
    content: str
    filename: str | None = None
    test_id: int | None = None


def access_where(user) -> str:
    if user["role"] == "teacher":
        return "m.teacher_id = :uid"
    return ("m.teacher_id IN (SELECT c.teacher_id FROM classes c "
            "JOIN users u ON u.class_id = c.id WHERE u.id = :uid)")


@router.get("/api/materials")
def list_materials(user=Depends(current_user)):
    with engine.connect() as conn:
        rows = conn.execute(text(
            "SELECT m.id, m.title, m.kind, m.filename, m.created_at, t.title AS test_title "
            "FROM materials m LEFT JOIN tests t ON t.id = m.test_id "
            "WHERE " + access_where(user) + " ORDER BY m.created_at DESC"),
            {"uid": user["id"]}).mappings().all()
    return [dict(r) for r in rows]


@router.get("/api/materials/{material_id}")
def get_material(material_id: int, user=Depends(current_user)):
    with engine.connect() as conn:
        row = conn.execute(text(
            "SELECT m.id, m.title, m.kind, m.filename, m.content FROM materials m "
            "WHERE m.id = :id AND " + access_where(user)),
            {"id": material_id, "uid": user["id"]}).mappings().first()
    if row is None:
        raise HTTPException(status_code=404, detail="Материал не найден")
    return dict(row)


@router.post("/api/materials", status_code=201)
def add_material(d: MaterialIn, user=Depends(teacher_only)):
    if not d.title.strip():
        raise HTTPException(status_code=400, detail="Введите название")
    if d.kind not in ("link", "text", "file"):
        raise HTTPException(status_code=400, detail="Тип: ссылка, текст или файл")
    if len(d.content) > 3_000_000:
        raise HTTPException(status_code=400, detail="Слишком большой файл (до 2 МБ)")
    if d.kind == "link" and not d.content.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="Ссылка должна начинаться с http:// или https://")
    if d.kind == "file" and not d.content.startswith("data:"):
        raise HTTPException(status_code=400, detail="Неверный файл")
    with engine.begin() as conn:
        if d.test_id is not None and conn.execute(text(
                "SELECT id FROM tests WHERE id = :t AND teacher_id = :u"),
                {"t": d.test_id, "u": user["id"]}).first() is None:
            raise HTTPException(status_code=404, detail="Тест не найден")
        res = conn.execute(text(
            "INSERT INTO materials (teacher_id, test_id, title, kind, content, filename) "
            "VALUES (:u, :t, :ti, :k, :c, :f)"),
            {"u": user["id"], "t": d.test_id, "ti": d.title.strip(),
             "k": d.kind, "c": d.content, "f": d.filename})
    return {"id": res.lastrowid}


@router.delete("/api/materials/{material_id}")
def delete_material(material_id: int, user=Depends(teacher_only)):
    with engine.begin() as conn:
        res = conn.execute(text("DELETE FROM materials WHERE id = :id AND teacher_id = :u"),
                           {"id": material_id, "u": user["id"]})
    if res.rowcount == 0:
        raise HTTPException(status_code=404, detail="Материал не найден")
    return {"deleted": True}
