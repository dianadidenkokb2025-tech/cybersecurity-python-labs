"""FastAPI-застосунок обліку спрацювань засобів захисту."""

import logging
import sqlite3
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from labs.lab03.config import DESCRIPTION
from labs.lab03.database import initialize_database
from labs.lab03.repository import NotFoundError
from labs.lab03.routers import categories, records
from shared.student import GROUP_NAME, STUDENT_NAME, VARIANT_NUMBER

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Створити відсутні таблиці під час запуску."""
    initialize_database()
    yield


app = FastAPI(
    title="Облік спрацювань засобів захисту",
    description=DESCRIPTION,
    lifespan=lifespan,
)
app.include_router(categories.router)
app.include_router(records.router)


@app.exception_handler(NotFoundError)
def handle_not_found(_request: Request, error: NotFoundError) -> JSONResponse:
    """Повернути 404."""
    return JSONResponse(status_code=404, content={"detail": str(error)})


@app.exception_handler(sqlite3.IntegrityError)
def handle_conflict(_request: Request, error: sqlite3.IntegrityError) -> JSONResponse:
    """Повернути 409 без технічних подробиць."""
    logger.warning("Порушення обмеження: %s", error)
    detail = "Конфлікт: значення вже існує або категорія містить записи"
    return JSONResponse(status_code=409, content={"detail": detail})


@app.exception_handler(sqlite3.Error)
def handle_database_error(_request: Request, error: sqlite3.Error) -> JSONResponse:
    """Записати помилку в журнал і повернути 500."""
    logger.error("Помилка бази даних", exc_info=error)
    return JSONResponse(status_code=500, content={"detail": "Помилка сервера"})


@app.get("/ping", summary="Перевірка доступності", tags=["service"])
def ping() -> dict[str, str]:
    """Перевірити, що API працює."""
    return {"status": "ok"}


@app.get("/student", summary="Дані студента", tags=["service"])
def student() -> dict[str, str | int]:
    """Повернути ПІБ, групу та варіант."""
    return {
        "student_name": STUDENT_NAME,
        "group_name": GROUP_NAME,
        "variant_number": VARIANT_NUMBER,
    }
