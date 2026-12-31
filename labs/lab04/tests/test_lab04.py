import json
from pathlib import Path
from unittest.mock import Mock

import pytest
import requests

from labs.lab04 import analysis, api_client, main

CVE = "CVE-2099-10001"
SAMPLE = Path(__file__).parents[1] / "data" / "nvd_sample.json"


@pytest.fixture
def payload():
    return json.loads(SAMPLE.read_text(encoding="utf-8"))


def cve_of(data):
    return data["vulnerabilities"][0]["cve"]


def cvss_of(data):
    return cve_of(data)["metrics"]["cvssMetricV31"][0]["cvssData"]


def report(data):
    record = analysis.extract_record(data, CVE)
    return analysis.build_report(record, CVE, 5)


@pytest.mark.parametrize(
    "score, impact, expected",
    [
        (6.9, "HIGH", "other"),
        (7.0, "HIGH", "review"),
        (7.1, "HIGH", "review"),
        (9.8, "LOW", "other"),
    ],
)
def test_rule(payload, score, impact, expected):
    cvss_of(payload).update(baseScore=score, confidentialityImpact=impact)
    assert report(payload)["decision"] == expected


def test_not_found():
    assert report({"vulnerabilities": []})["decision"] == "not_found"


def test_rejected(payload):
    cve_of(payload)["vulnStatus"] = "Rejected"
    assert report(payload)["decision"] == "rejected"


def test_missing_score(payload):
    del cve_of(payload)["metrics"]
    assert report(payload)["decision"] == "insufficient_data"


def test_missing_field(payload):
    del cvss_of(payload)["confidentialityImpact"]
    assert report(payload)["decision"] == "insufficient_data"


@pytest.mark.parametrize("bad", [None, "MEDIUM", 1])
def test_bad_field(payload, bad):
    cvss_of(payload)["confidentialityImpact"] = bad
    with pytest.raises(ValueError):
        report(payload)


@pytest.mark.parametrize("first_type, score", [("Secondary", 9.8), ("x", 2)])
def test_primary_priority(payload, first_type, score):
    entries = cve_of(payload)["metrics"]["cvssMetricV31"]
    first = {"type": first_type, "cvssData": {"baseScore": 2}}
    entries.insert(0, first)
    if first_type == "x":
        entries[1]["type"] = "Secondary"
    assert report(payload)["score"] == score


def fake_response(payload):
    response = Mock(spec=requests.Response)
    response.status_code = 200
    response.json.return_value = payload
    return response


@pytest.mark.parametrize("key", [None, " fake-key "])
def test_fetch(monkeypatch, payload, key):
    headers = {"Accept": "application/json"}
    if key:
        monkeypatch.setenv("NVD_API_KEY", key)
        headers["apiKey"] = "fake-key"
    get = Mock(return_value=fake_response(payload))
    monkeypatch.setattr(api_client.requests, "get", get)
    assert api_client.fetch_response(CVE) == payload
    get.assert_called_once_with(
        api_client.URL,
        params={"cveId": CVE},
        headers=headers,
        timeout=(3.05, 10),
        allow_redirects=False,
    )


@pytest.mark.parametrize(
    "error",
    [
        requests.ConnectionError(),
        requests.Timeout(),
        requests.HTTPError(response=Mock(status_code=500)),
    ],
)
def test_network_errors(monkeypatch, capsys, error):
    monkeypatch.setattr(api_client.requests, "get", Mock(side_effect=error))
    assert main.main(["--cve", CVE]) == 1
    output = capsys.readouterr()
    assert output.out == "" and output.err


def test_local_run(monkeypatch, capsys):
    monkeypatch.setattr(main, "VARIANT_NUMBER", 5)
    assert main.main(["--cve", CVE, "--input", str(SAMPLE)]) == 0
    assert json.loads(capsys.readouterr().out)["decision"] == "review"


@pytest.mark.parametrize("content", [None, "{bad"])
def test_bad_file(tmp_path, capsys, content):
    path = tmp_path / "data.json"
    if content:
        path.write_text(content, encoding="utf-8")
    assert main.main(["--cve", CVE, "--input", str(path)]) == 1
    assert capsys.readouterr().err


def test_bad_argument():
    with pytest.raises(SystemExit) as error:
        main.main(["--cve", "cve-1"])
    assert error.value.code == 2
