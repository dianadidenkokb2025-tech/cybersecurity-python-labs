"""Налаштування варіанта 5."""

UNIT = "events"
THRESHOLD = 15
MAX_INTEGER = 2**63 - 1
DEFAULT_LIMIT = 20
MAX_LIMIT = 100
MAX_BULK = 100
DESCRIPTION = (
    "Облік спрацювань засобів захисту (firewall, ids, antivirus). "
    f"value — кількість подій ({UNIT}), навчальний поріг: {THRESHOLD}."
)
