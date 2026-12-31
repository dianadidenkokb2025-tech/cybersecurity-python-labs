"""Pydantic-моделі запитів і відповідей."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from labs.lab03.config import MAX_INTEGER

Status = Literal["new", "in_progress", "done"]


class CategoryCreate(BaseModel):
    """Дані нової категорії."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    name: str = Field(min_length=2, max_length=40, description="Назва категорії")


class CategoryRead(CategoryCreate):
    """Категорія у відповіді."""

    id: int


class RecordCreate(BaseModel):
    """Дані нового запису."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    code: str = Field(min_length=3, max_length=40, description="Унікальний код")
    title: str = Field(min_length=3, max_length=120, description="Назва запису")
    category_id: int = Field(gt=0, le=MAX_INTEGER, strict=True)
    value: int = Field(ge=0, le=MAX_INTEGER, strict=True, description="Кількість подій")
    status: Status


class RecordReplace(RecordCreate):
    """Повна заміна змінюваних полів."""


class RecordRead(RecordCreate):
    """Запис у відповіді."""

    id: int
    category_name: str
