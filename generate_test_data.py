"""Генератор тестовых данных на русском для «Реестра судебных дел»."""
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

from constants import (
    STATUSES, CRIMINAL_ARTICLES, COURTS, SPECIALIZATIONS,
    EXPERTISE_TYPES, CONCLUSIONS,
)

DB_PATH = Path(__file__).parent / "database.db"

# Мужские ФИО
LAST_NAMES_M = ["Иванов", "Петров", "Сидоров", "Смирнов", "Кузнецов",
                "Попов", "Васильев", "Соколов", "Морозов", "Новиков",
                "Фёдоров", "Михайлов"]
FIRST_NAMES_M = ["Иван", "Пётр", "Сергей", "Алексей", "Дмитрий",
                 "Андрей", "Николай", "Владимир"]
PATRONYMICS_M = ["Иванович", "Петрович", "Сергеевич", "Алексеевич",
                 "Дмитриевич", "Андреевич", "Николаевич", "Владимирович"]

# Женские ФИО
LAST_NAMES_F = ["Иванова", "Петрова", "Сидорова", "Смирнова", "Кузнецова",
                "Попова", "Васильева", "Соколова", "Морозова", "Новикова"]
FIRST_NAMES_F = ["Мария", "Анна", "Елена", "Ольга", "Татьяна",
                 "Наталья", "Ирина", "Светлана"]
PATRONYMICS_F = ["Ивановна", "Петровна", "Сергеевна", "Алексеевна",
                 "Дмитриевна", "Андреевна", "Николаевна", "Владимировна"]

# Специализация → id экспертов этой специализации
SPEC_TO_INDEXES = {spec: [] for spec in SPECIALIZATIONS}

# Тип экспертизы → специализация эксперта
TYPE_TO_SPEC = {
    "Почерковедческая": "Почерковедение",
    "Баллистическая": "Баллистика",
    "ДНК": "ДНК-анализ",
    "Трасологическая": "Трасология",
    "Судебно-медицинская": "Медицинская экспертиза",
    "Психиатрическая": "Психиатрическая экспертиза",
    "Финансово-экономическая": "Финансово-экономическая экспертиза",
    "Компьютерно-техническая": "Компьютерно-техническая экспертиза",
}


def connect():
    """Открывает соединение с БД."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables(conn):
    """Создаёт таблицы, если их нет."""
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


def clear_tables(conn):
    """Очищает таблицы перед генерацией (чтобы не было дублей)."""
    cur = conn.cursor()
    cur.execute("DELETE FROM expertises")
    cur.execute("DELETE FROM experts")
    cur.execute("DELETE FROM cases")
    cur.execute("DELETE FROM sqlite_sequence")
    conn.commit()


def make_fio():
    """Генерирует случайное русское ФИО (мужское или женское)."""
    if random.random() < 0.5:
        return f"{random.choice(LAST_NAMES_M)} {random.choice(FIRST_NAMES_M)} {random.choice(PATRONYMICS_M)}"
    return f"{random.choice(LAST_NAMES_F)} {random.choice(FIRST_NAMES_F)} {random.choice(PATRONYMICS_F)}"


def random_date(start_year=2023, end_year=2025):
    """Случайная дата в диапазоне."""
    start = date(start_year, 1, 1)
    end = date(end_year, 12, 31)
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))


def generate_experts(conn, count=10):
    """Создаёт экспертов и запоминает их id по специализациям."""
    cur = conn.cursor()
    for i in range(count):
        spec = SPECIALIZATIONS[i % len(SPECIALIZATIONS)]
        fio = make_fio()
        cur.execute(
            "INSERT INTO experts (full_name, specialization) VALUES (?, ?)",
            (fio, spec),
        )
        SPEC_TO_INDEXES[spec].append(cur.lastrowid)
    conn.commit()
    print(f"Создано экспертов: {count}")


def generate_cases(conn, count=25):
    """Создаёт дела и возвращает их id."""
    cur = conn.cursor()
    case_ids = []
    for i in range(1, count + 1):
        year = random.choice([2023, 2024, 2025])
        number = f"{year}-{i:03d}"
        article = random.choice(CRIMINAL_ARTICLES)
        court = random.choice(COURTS)
        d = random_date(year, year)
        status = random.choice(STATUSES)
        cur.execute(
            "INSERT INTO cases (number, article, court, date, status) "
            "VALUES (?, ?, ?, ?, ?)",
            (number, article, court, d.isoformat(), status),
        )
        case_ids.append(cur.lastrowid)
    conn.commit()
    print(f"Создано дел: {count}")
    return case_ids


def generate_expertises(conn, case_ids, count=35):
    """Создаёт экспертизы, привязанные к делам и подходящим экспертам."""
    cur = conn.cursor()
    for _ in range(count):
        case_id = random.choice(case_ids)
        expertise_type = random.choice(list(EXPERTISE_TYPES.keys()))
        spec = TYPE_TO_SPEC[expertise_type]
        expert_id = random.choice(SPEC_TO_INDEXES[spec])
        d_start = random_date(2023, 2025)
        d_end = d_start + timedelta(days=random.randint(5, 90))
        conclusion = random.choice(CONCLUSIONS)
        icon_path = EXPERTISE_TYPES[expertise_type]
        cur.execute(
            "INSERT INTO expertises "
            "(case_id, expert_id, type, date_start, date_end, conclusion, icon_path) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (case_id, expert_id, expertise_type,
             d_start.isoformat(), d_end.isoformat(), conclusion, icon_path),
        )
    conn.commit()
    print(f"Создано экспертиз: {count}")


def main():
    """Точка входа генератора."""
    random.seed(42)  # фиксируем seed — данные воспроизводимы
    conn = connect()
    try:
        create_tables(conn)
        clear_tables(conn)
        generate_experts(conn, count=10)
        case_ids = generate_cases(conn, count=25)
        generate_expertises(conn, case_ids, count=35)
        print(f"\nГотово. База данных: {DB_PATH}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()