# Лабораторні 1, 2, 4 (варіант 5)

Запуск із кореня репозиторію (Python 3.12+):

    pip install -r requirements.txt
    python -m labs.lab01.main
    python -m labs.lab02.main demo
    python -m labs.lab02.main analyze --targets labs/lab02/data/targets.json \
        --out-csv labs/lab02/data/scan_results.csv
    python -m labs.lab04.main --cve CVE-2099-10001 \
        --input labs/lab04/data/nvd_sample.json
    python -m labs.lab04.main --cve CVE-2021-44228
    python -m pytest labs/lab04/tests -q
    ruff check .

ЛР 4: review, якщо score >= 7.0 і confidentialityImpact == HIGH.
Звіт: cve_id, variant, description, vuln_status, cvss_version, score,
score_source, vector, rule, observed, decision.

## Лабораторна 3

    python -m labs.lab03.seed
    uvicorn labs.lab03.main:app --reload

Деталі: labs/lab03/README.md
