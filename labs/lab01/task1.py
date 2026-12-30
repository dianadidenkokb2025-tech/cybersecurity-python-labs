"""Аналізатор надійності паролів (варіант 5)."""

import random

PASSWORDS = [
    "DataS3cur3!",
    "123",
    "Crypt0@Analysis",
    "test123",
    "Quantum#2023",
    "access",
    "Secur1ty@Pro",
    "password1",
    "Adv@nced123",
    "guest123",
]
MIN_LENGTH = 12
FORBIDDEN = {"123", "test123", "access", "password1", "guest123", "admin"}


def rate(password, all_passwords):
    """Повернути рівень надійності пароля."""
    if password in FORBIDDEN or len(password) < MIN_LENGTH:
        return "Заборонений"
    met = sum(
        [
            any(c.isdigit() for c in password),
            any(c.isupper() for c in password),
            any(not c.isalnum() for c in password),
        ]
    )
    if met <= 1:
        return "Слабкий"
    if met == 2:
        return "Середній"
    unique = all_passwords.count(password) == 1
    if len(password) >= MIN_LENGTH + 4 and unique:
        return "Дуже сильний"
    return "Сильний"


def run():
    """Додати три дублікати та вивести таблицю."""
    items = PASSWORDS.copy()
    indexes = random.sample(range(len(PASSWORDS)), 3)
    items += [PASSWORDS[i] for i in indexes]
    print(f"{'Пароль':<20}{'Оцінка'}")
    for password in items:
        print(f"{password:<20}{rate(password, items)}")
