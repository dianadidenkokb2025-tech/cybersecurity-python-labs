"""CLI для перегляду запису CVE."""

import argparse
import json
import re
import sys
from pathlib import Path

import requests

from labs.lab04 import analysis, api_client
from shared.student import VARIANT_NUMBER


def load_response(path):
    """Прочитати локальну відповідь NVD."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _cve(value):
    if not re.fullmatch(r"CVE-[0-9]{4}-[0-9]{4,}", value):
        raise argparse.ArgumentTypeError("формат CVE-YYYY-NNNN")
    return value


def _fail(message, code=1):
    print(message, file=sys.stderr)
    return code


def main(argv=None):
    """Повернути код завершення."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--cve", required=True, type=_cve)
    parser.add_argument("--input")
    args = parser.parse_args(argv)
    if type(VARIANT_NUMBER) is not int or not 1 <= VARIANT_NUMBER <= 15:
        return _fail("Номер варіанта має бути від 1 до 15", 2)
    try:
        if args.input is not None:
            payload = load_response(args.input)
        else:
            payload = api_client.fetch_response(args.cve)
        record = analysis.extract_record(payload, args.cve)
        report = analysis.build_report(record, args.cve, VARIANT_NUMBER)
    except requests.exceptions.JSONDecodeError:
        return _fail("Сервіс повернув неправильний JSON")
    except requests.Timeout:
        return _fail("Перевищено час очікування")
    except requests.ConnectionError:
        return _fail("Помилка з'єднання")
    except requests.HTTPError as error:
        code = getattr(error.response, "status_code", "?")
        return _fail(f"HTTP-помилка: {code}")
    except requests.RequestException:
        return _fail("Помилка запиту")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return _fail("Файл не є коректним UTF-8 JSON")
    except OSError:
        return _fail("Не вдалося прочитати файл")
    except ValueError as error:
        return _fail(f"Помилка даних: {error}")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
