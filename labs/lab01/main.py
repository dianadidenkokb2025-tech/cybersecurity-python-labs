"""Запуск усіх завдань ЛР №1."""

from labs.lab01 import task1, task2, task3
from shared.student import GROUP_NAME, STUDENT_NAME, VARIANT_NUMBER


def main():
    """Виконати три завдання."""
    print(f"{STUDENT_NAME}, {GROUP_NAME}, варіант {VARIANT_NUMBER}")
    task1.run()
    task2.run()
    task3.run()


if __name__ == "__main__":
    main()
