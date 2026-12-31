"""Початкове заповнення бази з data/seed.json."""

import json
import logging
import sqlite3

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from labs.lab03 import repository
from labs.lab03.database import BASE_DIR, initialize_database
from labs.lab03.schemas import CategoryCreate, RecordCreate

SEED_PATH = BASE_DIR / "data" / "seed.json"
logger = logging.getLogger(__name__)


class CategorySeed(CategoryCreate):
    """Категорія з визначеним id."""

    id: int = Field(gt=0, strict=True)


class SeedData(BaseModel):
    """Структура файлу seed.json."""

    model_config = ConfigDict(extra="forbid")

    categories: list[CategorySeed] = Field(min_length=3, max_length=3)
    records: list[RecordCreate] = Field(min_length=8, max_length=8)


def main() -> int:
    """Перевірити JSON і заповнити базу однією транзакцією."""
    logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
    try:
        raw = json.loads(SEED_PATH.read_text(encoding="utf-8"))
        data = SeedData.model_validate(raw).model_dump()
        initialize_database()
        added = repository.seed_database(data["categories"], data["records"])
    except (
        OSError,
        ValueError,
        ValidationError,
        sqlite3.Error,
        repository.NotFoundError,
    ) as error:
        logger.error("Базу не заповнено: %s", error)
        return 1
    if added:
        logger.info("Додано 3 категорії та 8 записів")
    else:
        logger.info("База вже містить дані, змін не внесено")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
