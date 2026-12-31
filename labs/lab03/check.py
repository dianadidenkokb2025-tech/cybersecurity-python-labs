"""Ручна перевірка сценаріїв: python -m labs.lab03.check <номер>."""

import json
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE_URL = "http://127.0.0.1:8000"


def call(method: str, path: str, expected: int, body: object = None) -> object:
    """Виконати запит і показати код та відповідь."""
    data = None if body is None else json.dumps(body).encode()
    request = Request(
        BASE_URL + path,
        data=data,
        method=method,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urlopen(request, timeout=5) as response:
            code, text = response.status, response.read().decode()
    except HTTPError as error:
        code, text = error.code, error.read().decode()
    mark = "OK" if code == expected else f"ПОМИЛКА, очікувано {expected}"
    print(f"\n{method} {path}")
    if body is not None:
        print("Тіло:", json.dumps(body, ensure_ascii=False))
    print(f"HTTP {code} [{mark}]")
    print(text[:600])
    return json.loads(text) if text else None


def record(code: str, **changes: object) -> dict:
    """Сформувати тіло запису."""
    data = {
        "code": code,
        "title": "Тестовий запис",
        "category_id": 1,
        "value": 16,
        "status": "new",
    }
    return {**data, **changes}


def count() -> int:
    """Порахувати всі записи, проходячи сторінками."""
    total = 0
    while True:
        url = f"{BASE_URL}/records?limit=100&offset={total}"
        with urlopen(url, timeout=5) as response:
            page = json.loads(response.read())
        total += len(page)
        if len(page) < 100:
            return total


def run(number: str) -> None:
    """Виконати один сценарій."""
    tag = f"T{int(time.time())}"
    if number == "2":
        for path in ("/ping", "/student", "/categories"):
            call("GET", path, 200)
    elif number == "3":
        new_id = call("POST", "/records", 201, record(tag))["id"]
        call("GET", f"/records/{new_id}", 200)
        call("PUT", f"/records/{new_id}", 200, record(tag, value=20, status="done"))
        call("DELETE", f"/records/{new_id}", 204)
        call("GET", f"/records/{new_id}", 404)
    elif number == "4":
        call("GET", "/records?category_id=1&status=new", 200)
        call("GET", "/records?min_value=15&limit=2&offset=1", 200)
    elif number == "5":
        print("Записів до:", count())
        for changes in ({"value": -1}, {"title": ""}, {"status": "closed"}):
            call("POST", "/records", 422, record(tag, **changes))
        call("GET", "/records?limit=0", 422)
        print("Записів після:", count())
    elif number == "6":
        for value in (1.5, "10", 2**63):
            call("POST", "/records", 422, record(tag, value=value))
    elif number == "7":
        call("GET", "/records/999999", 404)
        call("POST", "/records", 404, record(tag, category_id=999999))
    elif number == "8":
        call("POST", "/records", 409, record("V05-01"))
        call("POST", "/categories", 409, {"name": "firewall"})
    elif number == "9":
        call("DELETE", "/categories/1", 409)
        new_id = call("POST", "/categories", 201, {"name": tag})["id"]
        call("DELETE", f"/categories/{new_id}", 204)
    elif number == "10":
        print("Записів до:", count())
        call("POST", "/records/bulk", 201, [record(f"{tag}-A"), record(f"{tag}-B")])
        print("Записів після:", count())
    elif number in ("11", "12"):
        second = (
            record("V05-01")
            if number == "11"
            else record(f"{tag}-B", category_id=999999)
        )
        print("Записів до:", count())
        expected = 409 if number == "11" else 404
        call("POST", "/records/bulk", expected, [record(f"{tag}-ROLLBACK"), second])
        print("Записів після:", count())
        with urlopen(f"{BASE_URL}/records?limit=100", timeout=5) as response:
            codes = [item["code"] for item in json.loads(response.read())]
        print("Перший елемент збережено:", f"{tag}-ROLLBACK" in codes)
    elif number == "13":
        print("Записів до:", count())
        call("GET", "/records?" + urlencode({"q": "' OR 1=1 --"}), 200)
        print("Записів після:", count())
    elif number == "14a":
        call("POST", "/records", 201, record(tag, title="Запис до перезапуску"))
    elif number == "14b":
        call("GET", "/records?" + urlencode({"q": "до перезапуску"}), 200)
    else:
        print("Сценарії: 2-13, 14a, 14b")


if __name__ == "__main__":
    try:
        run(sys.argv[1] if len(sys.argv) > 1 else "")
    except URLError:
        print("Сервер недоступний: спочатку запустіть uvicorn")
