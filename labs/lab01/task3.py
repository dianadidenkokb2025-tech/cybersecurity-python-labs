"""Хешування, CSV-база та JSON-журнал (варіант 5)."""

import csv
import functools
import hashlib
import json
from datetime import datetime
from pathlib import Path

from shared.student import VARIANT_NUMBER

DATA = Path(__file__).parent / "data"
USERS_CSV = DATA / "users.csv"
LOG = DATA / "log.json"
MIN_LENGTH = 16
SALT = str(VARIANT_NUMBER).zfill(5)


class ValidationError(Exception):
    """Пароль не відповідає вимогам."""


def generate_hash(password: str, salt: str = "00000") -> str:
    """Повернути SHA3-256 від пароля із сіллю."""
    if not password or not salt:
        raise ValueError("Пароль і сіль не можуть бути порожніми")
    if len(password) < MIN_LENGTH:
        raise ValidationError("Пароль закороткий")
    return hashlib.sha3_256((password + salt).encode()).hexdigest()


def create_user(username, password):
    """Повернути пару (логін, хеш)."""
    return username, generate_hash(password, SALT)


def create_users(users_list):
    """Записати користувачів у CSV."""
    DATA.mkdir(parents=True, exist_ok=True)
    rows = [create_user(*user) for user in users_list]
    with USERS_CSV.open("w", newline="", encoding="utf-8") as file:
        csv.writer(file).writerows(rows)


def read_users():
    """Прочитати базу з CSV."""
    with USERS_CSV.open(newline="", encoding="utf-8") as file:
        return [tuple(row) for row in csv.reader(file)]


def log_event(func):
    """Записувати кожну спробу входу (без паролів)."""

    @functools.wraps(func)
    def wrapper(username, password):
        success = False
        try:
            success = func(username, password)
            return success
        finally:
            events = []
            if LOG.exists():
                events = json.loads(LOG.read_text(encoding="utf-8"))
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            events.append(
                {
                    "event": "login",
                    "user": username,
                    "result": "success" if success else "failure",
                    "timestamp": now,
                    "args": [],
                    "kwargs": {},
                }
            )
            text = json.dumps(events, ensure_ascii=False, indent=2)
            LOG.write_text(text, encoding="utf-8")

    return wrapper


@log_event
def login(username: str, password: str) -> bool:
    """Перевірити логін і пароль."""
    if not username or not password:
        raise ValueError("Порожній логін або пароль")
    digest = hashlib.sha3_256((password + SALT).encode()).hexdigest()
    return (username, digest) in read_users()


def run():
    """Зареєструвати 10 користувачів і перевірити вхід."""
    users_to_register = tuple(
        (f"user{i}", f"Str0ng@Password_{i:02}") for i in range(1, 11)
    )
    try:
        create_users(users_to_register)
        for username, digest in read_users():
            print(f"{username:<10}{digest}")
        print(login("user1", "Str0ng@Password_01"))
        print(login("user1", "wrong-password-000"))
        login("", "")
    except (ValueError, ValidationError) as error:
        print(f"Помилка даних: {error}")
    except (FileNotFoundError, PermissionError, OSError) as error:
        print(f"Помилка файла: {error}")
