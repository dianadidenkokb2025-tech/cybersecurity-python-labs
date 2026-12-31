"""Маршрути записів."""

from typing import Annotated

from fastapi import APIRouter, Body, Path, Query

from labs.lab03 import repository
from labs.lab03.config import DEFAULT_LIMIT, MAX_BULK, MAX_INTEGER, MAX_LIMIT
from labs.lab03.schemas import RecordCreate, RecordRead, RecordReplace, Status

router = APIRouter(prefix="/records", tags=["records"])

NOT_FOUND = {404: {"description": "Запис або категорію не знайдено"}}
CONFLICT = {409: {"description": "Код запису вже існує"}}

RecordId = Annotated[
    int, Path(gt=0, le=MAX_INTEGER, description="Ідентифікатор запису")
]


@router.get("", summary="Список записів")
def read_records(
    category_id: Annotated[
        int | None, Query(gt=0, le=MAX_INTEGER, description="Фільтр за категорією")
    ] = None,
    status: Annotated[Status | None, Query(description="Фільтр за статусом")] = None,
    min_value: Annotated[
        int | None, Query(ge=0, le=MAX_INTEGER, description="Мінімум подій")
    ] = None,
    q: Annotated[
        str | None,
        Query(min_length=1, max_length=120, description="Підрядок у title"),
    ] = None,
    limit: Annotated[
        int, Query(ge=1, le=MAX_LIMIT, description="Кількість записів")
    ] = DEFAULT_LIMIT,
    offset: Annotated[
        int, Query(ge=0, le=MAX_INTEGER, description="Скільки пропустити")
    ] = 0,
) -> list[RecordRead]:
    """Отримати записи за фільтрами."""
    return repository.list_records(
        category_id=category_id,
        status=status,
        min_value=min_value,
        q=q,
        limit=limit,
        offset=offset,
    )


@router.get("/{record_id}", summary="Один запис", responses=NOT_FOUND)
def read_record(record_id: RecordId) -> RecordRead:
    """Отримати запис за id."""
    return repository.get_record(record_id)


@router.post(
    "",
    status_code=201,
    summary="Створити запис",
    responses={**NOT_FOUND, **CONFLICT},
)
def add_record(record: RecordCreate) -> RecordRead:
    """Створити запис."""
    return repository.create_record(record.model_dump())


@router.post(
    "/bulk",
    status_code=201,
    summary="Пакетне створення",
    responses={**NOT_FOUND, **CONFLICT},
)
def add_records(
    records: Annotated[list[RecordCreate], Body(min_length=1, max_length=MAX_BULK)],
) -> list[RecordRead]:
    """Зберегти всі записи пакета або жодного."""
    return repository.create_records([record.model_dump() for record in records])


@router.put(
    "/{record_id}",
    summary="Замінити запис",
    responses={**NOT_FOUND, **CONFLICT},
)
def replace_record(record_id: RecordId, record: RecordReplace) -> RecordRead:
    """Повністю замінити змінювані поля."""
    return repository.replace_record(record_id, record.model_dump())


@router.delete(
    "/{record_id}",
    status_code=204,
    summary="Видалити запис",
    responses=NOT_FOUND,
)
def remove_record(record_id: RecordId) -> None:
    """Видалити запис."""
    repository.delete_record(record_id)
