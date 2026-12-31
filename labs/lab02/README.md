# ЛР №2, варіант 5: сканер доступності сервісів і портів

## Установлення (з кореня репозиторію)

    pip install -r requirements.txt

## Структура

    labs/lab02/
    ├── main.py           команди demo та analyze
    ├── task1.py          класи User, Admin, Session, AuditLog, UserAccount
    ├── task2.py          сканер
    └── data/targets.json дані варіанта 5 (data_v05 з lab2_data.zip)

## Запуск

    python -m labs.lab02.main demo
    python -m labs.lab02.main analyze --targets labs/lab02/data/targets.json \
        --timeout 1 --out-csv labs/lab02/data/scan_results.csv --verbose

## Параметри

- `--targets`: JSON зі списком об'єктів `host`, `port`;
- `--timeout`: тайм-аут у секундах, додатне число (типово 1);
- `--out-csv`: файл результатів;
- `--verbose`: докладні повідомлення.

## Помилки

Записи з неправильним хостом або портом пропускаються з попередженням.
Тайм-аут, помилка DNS чи з'єднання дають статус OFFLINE. Якщо файл
відсутній або не є списком у форматі JSON, програма завершується з кодом 1.
