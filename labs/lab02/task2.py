"""Сканер доступності сервісів (варіант 5)."""

import csv
import ipaddress
import json
import logging
import re
import socket
import time
from dataclasses import asdict, dataclass
from pathlib import Path

logger = logging.getLogger(__name__)
SERVICES = {22: "SSH", 80: "HTTP", 443: "HTTPS", 5432: "PostgreSQL"}
DOMAIN = re.compile(r"(?=.{1,253}$)([A-Za-z0-9-]{1,63}\.)*[A-Za-z][A-Za-z0-9-]{0,62}")


@dataclass
class Result:
    """Результат перевірки порту."""

    host: str
    port: int
    service: str
    status: str
    response_time: str
    notes: str


def valid_host(host):
    """Перевірити IP-адресу або домен."""
    if re.fullmatch(r"[\d.]+", host):
        try:
            ipaddress.ip_address(host)
        except ValueError:
            return False
        return True
    return bool(DOMAIN.fullmatch(host))


def load_targets(path):
    """Прочитати цілі з JSON, пропустивши неправильні записи."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise TypeError("Очікується список цілей")
    targets = []
    for item in data:
        if not isinstance(item, dict):
            logger.warning("Пропущено запис: %r", item)
            continue
        host, port = item.get("host"), item.get("port")
        if not isinstance(host, str) or not valid_host(host):
            logger.warning("Пропущено, неправильний хост: %r", host)
        elif type(port) is not int or not 0 < port < 65536:
            logger.warning("Пропущено, неправильний порт: %s:%r", host, port)
        else:
            targets.append(item)
    return targets


def scan(target, timeout):
    """Спробувати TCP-з'єднання."""
    host, port = target["host"], target["port"]
    service = target.get("service") or SERVICES.get(port, "-")
    start = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            elapsed = (time.perf_counter() - start) * 1000
        return Result(host, port, service, "ONLINE", f"{elapsed:.1f} ms", "OK")
    except TimeoutError:
        return Result(host, port, service, "OFFLINE", "TIMEOUT", "Connection timed out")
    except socket.gaierror:
        return Result(host, port, service, "OFFLINE", "-", "DNS error")
    except OSError:
        return Result(host, port, service, "OFFLINE", "-", "Connection failed")


def analyze(targets, timeout, out_csv):
    """Перевірити цілі, вивести статистику та зберегти CSV."""
    if timeout <= 0:
        raise ValueError("timeout має бути додатним")
    logger.info("Starting service availability scan from %s", targets)
    results = []
    for target in load_targets(targets):
        result = scan(target, timeout)
        logger.debug("%s:%s %s", result.host, result.port, result.status)
        results.append(result)
    print(f"{'Host':<26}{'Port':<7}{'Service':<12}{'Status':<9}Time")
    for r in results:
        print(
            f"{r.host:<26}{r.port:<7}{r.service:<12}{r.status:<9}"
            f"{r.response_time}  {r.notes}"
        )
    total = len(results)
    online = sum(r.status == "ONLINE" for r in results)
    percent = online / total * 100 if total else 0
    print(f"Total: {total}; Online: {online} ({percent:.1f}%)")
    print(f"Offline: {total - online}")
    path = Path(out_csv)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, Result.__annotations__)
        writer.writeheader()
        writer.writerows(asdict(r) for r in results)
    logger.info("Звіт збережено: %s", path)
