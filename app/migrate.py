"""Добавляет в базу всё нужное. Запускать можно сколько угодно раз."""
import os
import re
import secrets

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()


def create_base_tables(engine):
    """Пустая база (например, новая облачная): создаём таблицы из db/schema.sql, без тестовых данных."""
    with engine.connect() as conn:
        if conn.execute(text("SELECT COUNT(*) FROM information_schema.tables "
                             "WHERE table_schema = DATABASE() AND table_name = 'users'")).scalar():
            return
    sql = open(os.path.join(os.path.dirname(__file__), "..", "db", "schema.sql"), encoding="utf-8").read()
    sql = re.sub(r"--[^\n]*", "", sql)
    with engine.begin() as conn:
        for part in sql.split(";"):
            if part.strip() and not part.strip().upper().startswith("USE "):
                conn.execute(text(part))


def migrate(engine):
    create_base_tables(engine)
    with engine.begin() as conn:
        def has(table, column=None):
            sql = ("SELECT COUNT(*) FROM information_schema.columns "
                   "WHERE table_schema = DATABASE() AND table_name = :t")
            if column:
                sql += " AND column_name = :c"
            return conn.execute(text(sql), {"t": table, "c": column}).scalar() > 0

        def add(table, column, kind):
            if not has(table, column):
                conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {kind}"))

        add("users", "avatar", "MEDIUMTEXT NULL")
        add("classes", "invite_code", "VARCHAR(12) NULL")
        # TiDB не умеет добавлять столбец и делать его уникальным одной командой, поэтому индекс создаём отдельно
        has_index = conn.execute(text(
            "SELECT COUNT(*) FROM information_schema.statistics WHERE table_schema = DATABASE() "
            "AND table_name = 'classes' AND index_name = 'uq_classes_invite'")).scalar() > 0
        if not has_index:
            try:
                conn.execute(text("CREATE UNIQUE INDEX uq_classes_invite ON classes (invite_code)"))
            except Exception as e:  # коды всё равно проверяются на уникальность в программе
                print("Предупреждение: уникальный индекс не создан:", e)
        if not has("materials"):
            conn.execute(text(
                "CREATE TABLE materials (id INT AUTO_INCREMENT PRIMARY KEY, teacher_id INT NOT NULL, "
                "test_id INT NULL, title VARCHAR(200) NOT NULL, kind ENUM('link','text','file') NOT NULL, "
                "content LONGTEXT NOT NULL, filename VARCHAR(255) NULL, "
                "created_at DATETIME DEFAULT CURRENT_TIMESTAMP, "
                "FOREIGN KEY (teacher_id) REFERENCES users(id) ON DELETE CASCADE, "
                "FOREIGN KEY (test_id) REFERENCES tests(id) ON DELETE SET NULL)"))
        for table in ("users", "classes", "tests", "sessions", "materials"):
            add(table, "deleted_at", "DATETIME NULL")
        if not has("session_grades"):
            conn.execute(text(
                "CREATE TABLE session_grades (session_id INT NOT NULL, student_id INT NOT NULL, grade TINYINT NOT NULL, "
                "PRIMARY KEY (session_id, student_id), "
                "FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE, "
                "FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE)"))
        if not has("final_grades"):
            conn.execute(text(
                "CREATE TABLE final_grades (class_id INT NOT NULL, student_id INT NOT NULL, grade TINYINT NOT NULL, "
                "PRIMARY KEY (class_id, student_id), "
                "FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE, "
                "FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE)"))
        # оценки из старой таблицы grades (по тесту) переносим в новую (по запуску теста)
        if has("grades", "test_id"):
            conn.execute(text(
                "INSERT IGNORE INTO session_grades (session_id, student_id, grade) "
                "SELECT s.id, g.student_id, g.grade FROM grades g "
                "JOIN users u ON u.id = g.student_id "
                "JOIN sessions s ON s.test_id = g.test_id AND s.class_id = u.class_id"))
        # классам без кода выдаём код
        for row in conn.execute(text("SELECT id FROM classes WHERE invite_code IS NULL")).all():
            conn.execute(text("UPDATE classes SET invite_code = :c WHERE id = :i"),
                         {"c": secrets.token_hex(3).upper(), "i": row.id})


if __name__ == "__main__":
    migrate(create_engine(os.getenv("DATABASE_URL")))
    print("База обновлена")