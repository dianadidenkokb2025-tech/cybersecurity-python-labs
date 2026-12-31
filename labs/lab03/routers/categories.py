"""Маршрути категорій."""

from typing import Annotated

from fastapi import APIRouter, Path

from labs.lab03 import repository
from labs.lab03.config import MAX_INTEGER
from labs.lab03.schemas import CategoryCreate, CategoryRead

router = APIRouter(prefix="/categories", tags=["categories"])

CategoryId = Annotated[
    int, Path(gt=0, le=MAX_INTEGER, description="Ідентифікатор категорії")
]


@router.get("", summary="Список категорій")
def read_categories() -> list[CategoryRead]:
    """Отримати всі категорії."""
    return repository.list_categories()


@router.post(
    "",
    status_code=201,
    summary="Створити категорію",
    responses={409: {"description": "Назва вже існує"}},
)
def add_category(category: CategoryCreate) -> CategoryRead:
    """Створити нову категорію."""
    return repository.create_category(category.name)


@router.delete(
    "/{category_id}",
    status_code=204,
    summary="Видалити порожню категорію",
    responses={
        404: {"description": "Категорію не знайдено"},
        409: {"description": "Категорія містить записи"},
    },
)
def remove_category(category_id: CategoryId) -> None:
    """Видалити категорію без записів."""
    repository.delete_category(category_id)
