"""Перевірка відповіді NVD та правило варіанта."""

import math

LEVELS = ("NONE", "LOW", "HIGH")
FIELDS = {
    "attackVector": ("NETWORK", "ADJACENT_NETWORK", "LOCAL", "PHYSICAL"),
    "attackComplexity": ("LOW", "HIGH"),
    "privilegesRequired": LEVELS,
    "userInteraction": ("NONE", "REQUIRED"),
    "scope": ("UNCHANGED", "CHANGED"),
    "confidentialityImpact": LEVELS,
    "integrityImpact": LEVELS,
    "availabilityImpact": LEVELS,
}
AV, AC, PR, UI, SC, CI, II, AI = FIELDS
RULES = {
    1: (7.0, AV, "NETWORK"),
    2: (8.0, AC, "LOW"),
    3: (7.0, PR, "NONE"),
    4: (8.0, UI, "NONE"),
    5: (7.0, CI, "HIGH"),
    6: (7.0, II, "HIGH"),
    7: (7.0, AI, "HIGH"),
    8: (9.0, SC, "CHANGED"),
    9: (5.0, AV, "LOCAL"),
    10: (6.0, PR, "LOW"),
    11: (6.0, UI, "REQUIRED"),
    12: (6.0, CI, "LOW"),
    13: (6.0, II, "LOW"),
    14: (6.0, AI, "LOW"),
    15: (8.0, AC, "HIGH"),
}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _text(source, key):
    if key not in source:
        return None
    value = source[key]
    _require(isinstance(value, str) and value, f"Неправильне поле {key}")
    return value


def extract_record(payload, cve_id):
    """Повернути словник cve з відповіді або None, якщо запису немає.

    Внутрішній запис: ключі status, description, metrics (сирий cve).
    """
    _require(isinstance(payload, dict), "Відповідь не є об'єктом")
    items = payload.get("vulnerabilities")
    _require(isinstance(items, list) and len(items) <= 1, "vulnerabilities")
    if not items:
        return None
    _require(isinstance(items[0], dict), "Неправильний елемент")
    cve = items[0].get("cve")
    _require(isinstance(cve, dict) and cve.get("id") == cve_id, "cve.id")
    description = None
    if "descriptions" in cve:
        entries = cve["descriptions"]
        _require(isinstance(entries, list), "descriptions")
        for entry in entries:
            _require(
                isinstance(entry, dict)
                and isinstance(entry.get("lang"), str)
                and isinstance(entry.get("value"), str),
                "descriptions",
            )
            if not description and entry["lang"] == "en":
                description = entry["value"] or None
    return {
        "status": _text(cve, "vulnStatus"),
        "description": description,
        "cve": cve,
    }


def _select_metric(cve):
    if "metrics" not in cve:
        return None
    metrics = cve["metrics"]
    _require(isinstance(metrics, dict), "metrics")
    if "cvssMetricV31" not in metrics:
        return None
    entries = metrics["cvssMetricV31"]
    _require(isinstance(entries, list), "cvssMetricV31")
    _require(all(isinstance(e, dict) for e in entries), "cvssMetricV31")
    if not entries:
        return None
    return next((e for e in entries if e.get("type") == "Primary"), entries[0])


def build_report(record, cve_id, variant):
    """Застосувати правило варіанта та сформувати звіт."""
    threshold, field, expected = RULES[variant]
    report = dict.fromkeys(
        (
            "cve_id",
            "variant",
            "description",
            "vuln_status",
            "cvss_version",
            "score",
            "score_source",
            "vector",
            "rule",
            "observed",
            "decision",
        )
    )
    report.update(
        cve_id=cve_id,
        variant=variant,
        rule={"threshold": threshold, "field": field, "expected": expected},
    )
    if record is None:
        report["decision"] = "not_found"
        return report
    status = record["status"]
    report.update(description=record["description"], vuln_status=status)
    if status == "Rejected":
        report["decision"] = "rejected"
        return report
    report["decision"] = "insufficient_data"
    metric = _select_metric(record["cve"]) if status else None
    if metric is None:
        return report
    data = metric.get("cvssData")
    _require(isinstance(data, dict), "cvssData")
    score = data.get("baseScore")
    _require(
        type(score) in (int, float) and 0 <= score <= 10 and math.isfinite(score),
        "baseScore",
    )
    if field in data:
        _require(data[field] in FIELDS[field], field)
    version = _text(data, "version")
    _require(version in (None, "3.1"), "version")
    report.update(
        cvss_version=version,
        score=score,
        score_source=_text(metric, "source"),
        vector=_text(data, "vectorString"),
        observed=data.get(field),
    )
    if field in data:
        match = score >= threshold and data[field] == expected
        report["decision"] = "review" if match else "other"
    return report
