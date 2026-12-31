# Лабораторна робота №3. Варіант 5

Облік спрацювань засобів захисту. Категорії: `firewall`, `ids`, `antivirus`.
`value` — кількість подій за навчальний інтервал (`events`), поріг — 15.

## Запуск (з кореня репозиторію)

```bash
pip install -r requirements.txt
python -m labs.lab03.seed
uvicorn labs.lab03.main:app --reload --host 127.0.0.1 --port 8000
```

Документація: http://127.0.0.1:8000/docs

## Приклади запитів

```bash
curl -i "http://127.0.0.1:8000/ping"
curl -i "http://127.0.0.1:8000/records?category_id=1&status=new&limit=5"
curl -i -X POST "http://127.0.0.1:8000/records" \
  -H "Content-Type: application/json" \
  -d '{"code":"V05-TEST","title":"Test","category_id":1,"value":16,"status":"new"}'
```

Перевірка сценаріїв (у другому терміналі): `python -m labs.lab03.check 2`
