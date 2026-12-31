"""Параметризовані SQL-запити."""

import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager

from labs.lab03.database import get_connection

SELECT_RECORDS = """
    SELECT r.id, r.code, r.title, r.category_id, r.value, r.status,
           c.name AS category_name
    FROM records AS r
    JOIN categories AS c ON c.id = r.category_id
"""


class NotFoundError(Exception):
    """Запис або категорія не існує."""


@contextmanager
def transaction(*, write: bool = False) -> Iterator[sqlite3.Connection]:
    """Відкрити з’єднання, підтвердити або скасувати зміни та закрити його."""
    with closing(get_connection()) as connection:
        connection.row_factory = sqlite3.Row
        with connection:
            if write:
                connection.execute("BEGIN IMMEDIATE")
            yield connection


def _require_category(connection: sqlite3.Connection, category_id: int) -> None:
    row = connection.execute(
        "SELECT 1 FROM categories WHERE id = ?", (category_id,)
    ).fetchone()
    if row is None:
        raise NotFoundError("Категорію не знайдено")


def _fetch_record(connection: sqlite3.Connection, record_id: int) -> dict:
    row = connection.execute(
        SELECT_RECORDS + " WHERE r.id = ?", (record_id,)
    ).fetchone()
    if row is None:
        raise NotFoundError("Запис не знайдено")
    return dict(row)


def _insert_record(connection: sqlite3.Connection, data: dict) -> int:
    _require_category(connection, data["category_id"])
    cursor = connection.execute(
        "INSERT INTO records (code, title, category_id, value, status) "
        "VALUES (:code, :title, :category_id, :value, :status)",
        data,
    )
    return cursor.lastrowid


def create_category(name: str) -> dict:
    """Створити категорію."""
    with transaction(write=True) as connection:
        cursor = connection.execute("INSERT INTO categories (name) VALUES (?)", (name,))
        return {"id": cursor.lastrowid, "name": name}


def list_categories() -> list[dict]:
    """Отримати категорії за зростанням id."""
    with transaction() as connection:
        rows = connection.execute("SELECT id, name FROM categories ORDER BY id")
        return [dict(row) for row in rows]


def delete_category(category_id: int) -> None:
    """Видалити порожню категорію."""
    with transaction(write=True) as connection:
        cursor = connection.execute(
            "DELETE FROM categories WHERE id = ?", (category_id,)
        )
        if cursor.rowcount == 0:
            raise NotFoundError("Категорію не знайдено")


def create_record(data: dict) -> dict:
    """Додати запис."""
    with transaction(write=True) as connection:
        record_id = _insert_record(connection, data)
        return _fetch_record(connection, record_id)


def create_records(items: list[dict]) -> list[dict]:
    """Додати пакет записів в одній транзакції."""
    with transaction(write=True) as connection:
        ids = [_insert_record(connection, data) for data in items]
        return [_fetch_record(connection, record_id) for record_id in ids]


def get_record(record_id: int) -> dict:
    """Отримати запис за id."""
    with transaction() as connection:
        return _fetch_record(connection, record_id)


def list_records(
    *,
    category_id: int | None = None,
    status: str | None = None,
    min_value: int | None = None,
    q: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> list[dict]:
    """Отримати записи з фільтрами та поділом на сторінки."""
    filters = (
        ("r.category_id = ?", category_id),
        ("r.status = ?", status),
        ("r.value >= ?", min_value),
        ("instr(r.title, ?) > 0", q),
    )
    active = [(sql, value) for sql, value in filters if value is not None]
    query = SELECT_RECORDS
    if active:
        query += " WHERE " + " AND ".join(sql for sql, _ in active)
    query += " ORDER BY r.id LIMIT ? OFFSET ?"
    params = [value for _, value in active] + [limit, offset]
    with transaction() as connection:
        return [dict(row) for row in connection.execute(query, params)]


def replace_record(record_id: int, data: dict) -> dict:
    """Замінити всі змінювані поля запису."""
    with transaction(write=True) as connection:
        _fetch_record(connection, record_id)
        _require_category(connection, data["category_id"])
        connection.execute(
            "UPDATE records SET code = :code, title = :title, "
            "category_id = :category_id, value = :value, status = :status "
            "WHERE id = :id",
            {**data, "id": record_id},
        )
        return _fetch_record(connection, record_id)


def delete_record(record_id: int) -> None:
    """Видалити запис."""
    with transaction(write=True) as connection:
        cursor = connection.execute("DELETE FROM records WHERE id = ?", (record_id,))
        if cursor.rowcount == 0:
            raise NotFoundError("Запис не знайдено")


def seed_database(categories: list[dict], records: list[dict]) -> bool:
    """Заповнити порожню базу; повернути False, якщо дані вже є."""
    with transaction(write=True) as connection:
        total = connection.execute(
            "SELECT (SELECT COUNT(*) FROM categories) + (SELECT COUNT(*) FROM records)"
        ).fetchone()[0]
        if total:
            return False
        connection.executemany(
            "INSERT INTO categories (id, name) VALUES (:id, :name)", categories
        )
        for data in records:
            _insert_record(connection, data)
        return True
