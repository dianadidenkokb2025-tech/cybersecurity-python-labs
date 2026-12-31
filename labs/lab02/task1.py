"""Модель користувача й облікового запису."""

import hashlib
import hmac
import os
import re
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import ClassVar

ITERATIONS = 200_000
SESSION_TIMEOUT_SEC = 900
EMAIL = re.compile(r"[A-Za-z]\w{2,63}@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+", re.ASCII)


def now():
    """Поточний час UTC."""
    return datetime.now(UTC)


class User:
    """Користувач із захищеним паролем."""

    def __init__(self, username, email, role="user", active=True):
        self.username = username
        self.email = email
        self.role = role
        self.active = active
        self.__password_hash = b""
        self.__password_salt = b""

    @property
    def email(self):
        """Адреса пошти."""
        return self._email

    @email.setter
    def email(self, value):
        if not EMAIL.fullmatch(value):
            raise ValueError("Неправильний email")
        self._email = value

    def _digest(self, password):
        return hashlib.pbkdf2_hmac(
            "sha256", password.encode(), self.__password_salt, ITERATIONS
        )

    def set_password(self, password: str):
        """Зберегти хеш пароля з новою сіллю."""
        self.__password_salt = os.urandom(16)
        self.__password_hash = self._digest(password)

    def check_password(self, password: str) -> bool:
        """Перевірити пароль."""
        return hmac.compare_digest(self.__password_hash, self._digest(password))

    def deactivate(self):
        """Вимкнути обліковий запис."""
        self.active = False

    def __str__(self):
        return f"{self.username} <{self.email}> [{self.role}]"


class Admin(User):
    """Адміністратор із дозволами."""

    def __init__(self, username, email, permissions=None):
        super().__init__(username, email, role="admin")
        self.permissions = set(permissions or ())

    def grant_permission(self, permission: str):
        """Надати дозвіл."""
        self.permissions.add(permission)

    def revoke_permission(self, permission: str):
        """Забрати дозвіл."""
        self.permissions.discard(permission)

    def has_permission(self, permission: str) -> bool:
        """Чи є дозвіл."""
        return permission in self.permissions

    def __str__(self):
        return f"{super().__str__()} права: {sorted(self.permissions)}"


class Session:
    """Сеанс користувача."""

    def __init__(self, ip: str):
        self.ip = ip
        self.login_time = now()
        self.last_activity = self.login_time

    def touch(self):
        """Оновити час активності."""
        self.last_activity = now()

    def is_active(self, timeout_sec: int) -> bool:
        """Чи не минув тайм-аут."""
        if timeout_sec <= 0:
            raise ValueError("timeout_sec має бути додатним")
        return now() - self.last_activity < timedelta(seconds=timeout_sec)


@dataclass
class Record:
    """Запис аудиту."""

    time: datetime
    username: str
    action: str


class AuditLog:
    """Журнал дій."""

    def __init__(self):
        self.records = []

    def add_log(self, username, action):
        """Додати запис."""
        self.records.append(Record(now(), username, action))

    def show_all(self):
        """Вивести всі записи."""
        for item in self.records:
            print(item.time.isoformat(), item.username, item.action)


class UserAccount:
    """Композиція користувача, сеансу та журналу."""

    TYPES: ClassVar[dict] = {
        "user": User,
        "session": (Session, type(None)),
        "audit": AuditLog,
    }

    def __init__(self, user, audit=None):
        self.user = user
        self.session = None
        self.audit = audit or AuditLog()

    def login(self, username, password, ip):
        """Увійти до системи."""
        ok = (
            username == self.user.username
            and self.user.active
            and self.user.check_password(password)
        )
        if ok:
            self.session = Session(ip)
            self.session.touch()
        self.audit.add_log(username, "login_success" if ok else "login_failure")
        return ok

    def is_authenticated(self):
        """Чи є чинний сеанс."""
        return self.session is not None and self.session.is_active(SESSION_TIMEOUT_SEC)

    def logout(self):
        """Завершити сеанс."""
        if self.session:
            self.session = None
            self.audit.add_log(self.user.username, "logout")

    def __getitem__(self, key):
        if key not in self.TYPES:
            raise KeyError(key)
        return getattr(self, key)

    def __setitem__(self, key, value):
        if key not in self.TYPES:
            raise KeyError(key)
        if not isinstance(value, self.TYPES[key]):
            raise TypeError(key)
        setattr(self, key, value)


def demo():
    """Показати роботу класів."""
    admin = Admin("diana", "diana_d@example.com")
    admin.set_password("Demo-Passw0rd!")
    admin.grant_permission("read_logs")
    print(admin, admin.has_permission("read_logs"))
    account = UserAccount(admin)
    print(account.login("diana", "wrong", "10.0.0.5"))
    print(account.login("diana", "Demo-Passw0rd!", "10.0.0.5"))
    admin.email = "diana_new@example.com"
    print(admin)
    try:
        admin.email = "bad"
    except ValueError as error:
        print(error)
    account["session"].last_activity -= timedelta(seconds=901)
    print("Активний:", account.is_authenticated())
    account.logout()
    account.audit.show_all()
