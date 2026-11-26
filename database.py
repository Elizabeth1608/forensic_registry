"""Модуль работы с базой данных SQLite для «Реестра судебных дел»."""
import sqlite3
import sys
import os
from pathlib import Path

# ─────────────────────────── ПУТЬ К БД ───────────────────────────
# Если запущено из .exe (PyInstaller), БД лежит рядом с .exe.
# Если из исходников — рядом с database.py.
if getattr(sys, 'frozen', False):
    APP_DIR = Path(os.path.dirname(sys.executable))
else:
    APP_DIR = Path(__file__).parent

DB_PATH = APP_DIR / "database.db"


def get_connection() -> sqlite3.Connection:
    """Возвращает соединение с БД с доступом к строкам по имени колонки."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    """Создаёт таблицы, если их нет. Вызывается при старте приложения."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS cases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            number TEXT NOT NULL UNIQUE,
            article TEXT,
            court TEXT,
            date TEXT,
            status TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS experts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            specialization TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS expertises (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            case_id INTEGER,
            expert_id INTEGER,
            type TEXT,
            date_start TEXT,
            date_end TEXT,
            conclusion TEXT,
            icon_path TEXT,
            FOREIGN KEY (case_id) REFERENCES cases(id),
            FOREIGN KEY (expert_id) REFERENCES experts(id)
        )
    """)
    conn.commit()
    conn.close()


# ─────────────────────────── CASES ───────────────────────────

def get_all_cases():
    """Все дела, отсортированные по дате (новые сверху)."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM cases ORDER BY date DESC").fetchall()
    conn.close()
    return rows


def get_case_by_id(case_id: int):
    """Одно дело по id или None."""
    conn = get_connection()
    row = conn.execute("SELECT * FROM cases WHERE id = ?", (case_id,)).fetchone()
    conn.close()
    return row


def search_cases(query: str):
    """Поиск дел по номеру, статье или суду."""
    pattern = f"%{query}%"
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM cases "
        "WHERE number LIKE ? OR article LIKE ? OR court LIKE ? "
        "ORDER BY date DESC",
        (pattern, pattern, pattern),
    ).fetchall()
    conn.close()
    return rows


def add_case(number: str, article: str, court: str, date: str, status: str) -> int:
    """Добавляет дело. Возвращает id. Бросает sqlite3.IntegrityError при дубле номера."""
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO cases (number, article, court, date, status) "
        "VALUES (?, ?, ?, ?, ?)",
        (number, article, court, date, status),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def update_case(case_id: int, number: str, article: str, court: str,
                date: str, status: str) -> None:
    """Обновляет дело по id."""
    conn = get_connection()
    conn.execute(
        "UPDATE cases SET number=?, article=?, court=?, date=?, status=? "
        "WHERE id=?",
        (number, article, court, date, status, case_id),
    )
    conn.commit()
    conn.close()


def delete_case(case_id: int) -> None:
    """Удаляет дело и все его экспертизы."""
    conn = get_connection()
    conn.execute("DELETE FROM expertises WHERE case_id=?", (case_id,))
    conn.execute("DELETE FROM cases WHERE id=?", (case_id,))
    conn.commit()
    conn.close()


# ─────────────────────────── EXPERTS ───────────────────────────

def get_all_experts():
    """Все эксперты по алфавиту."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM experts ORDER BY full_name"
    ).fetchall()
    conn.close()
    return rows


def add_expert(full_name: str, specialization: str) -> int:
    """Добавляет эксперта. Возвращает id."""
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO experts (full_name, specialization) VALUES (?, ?)",
        (full_name, specialization),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


# ─────────────────────────── EXPERTISES ───────────────────────────

def get_expertises_for_case(case_id: int):
    """Экспертизы конкретного дела с ФИО эксперта (JOIN)."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT e.*, ex.full_name AS expert_name "
        "FROM expertises e "
        "LEFT JOIN experts ex ON ex.id = e.expert_id "
        "WHERE e.case_id = ? "
        "ORDER BY e.date_start DESC",
        (case_id,),
    ).fetchall()
    conn.close()
    return rows


def add_expertise(case_id: int, expert_id: int, expertise_type: str,
                  date_start: str, date_end: str,
                  conclusion: str, icon_path: str) -> int:
    """Добавляет экспертизу к делу. Возвращает id."""
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO expertises "
        "(case_id, expert_id, type, date_start, date_end, conclusion, icon_path) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (case_id, expert_id, expertise_type,
         date_start, date_end, conclusion, icon_path),
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


def delete_expertise(expertise_id: int) -> None:
    """Удаляет экспертизу по id."""
    conn = get_connection()
    conn.execute("DELETE FROM expertises WHERE id=?", (expertise_id,))
    conn.commit()
    conn.close()


# ─────────────────────────── STATS ───────────────────────────

def get_stats() -> dict:
    """Возвращает статистику для главного окна."""
    conn = get_connection()
    total = conn.execute("SELECT COUNT(*) FROM cases").fetchone()[0]
    by_status = conn.execute(
        "SELECT status, COUNT(*) AS cnt FROM cases GROUP BY status"
    ).fetchall()
    by_court = conn.execute(
        "SELECT court, COUNT(*) AS cnt FROM cases GROUP BY court "
        "ORDER BY cnt DESC"
    ).fetchall()
    experts_count = conn.execute("SELECT COUNT(*) FROM experts").fetchone()[0]
    expertises_count = conn.execute("SELECT COUNT(*) FROM expertises").fetchone()[0]
    conn.close()
    return {
        "total": total,
        "by_status": by_status,
        "by_court": by_court,
        "experts": experts_count,
        "expertises": expertises_count,
    }