"""Клієнт NVD CVE API 2.0."""

import os

import requests

URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"


def build_headers() -> dict:
    """Заголовки запиту з необов'язковим ключем."""
    headers = {"Accept": "application/json"}
    key = os.getenv("NVD_API_KEY", "").strip()
    if key:
        headers["apiKey"] = key
    return headers


def fetch_response(cve_id: str):
    """Виконати один GET-запит і декодувати JSON."""
    response = requests.get(
        URL,
        params={"cveId": cve_id},
        headers=build_headers(),
        timeout=(3.05, 10),
        allow_redirects=False,
    )
    response.raise_for_status()
    if response.status_code != 200:
        raise requests.HTTPError("Неочікуваний статус", response=response)
    return response.json()
