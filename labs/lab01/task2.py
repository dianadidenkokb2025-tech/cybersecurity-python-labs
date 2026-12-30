"""Система контролю доступу (варіант 5)."""

# логін: (роль, рівень допуску, відділ, активний)
_ROWS = {
    "forensic_lead": ("forensic_analyst", 4, "Forensics", True),
    "compliance_off": ("compliance_officer", 3, "Compliance", True),
    "trainee_sec": ("trainee", 1, "Training", True),
    "vendor_tech": ("vendor_support", 2, "Vendor", True),
    "archived_usr": ("archived", 1, "Archive", False),
}
KEYS = ("role", "clearance", "department", "active")
USERS = {name: dict(zip(KEYS, row)) for name, row in _ROWS.items()}
RESOURCES = [
    ("forensic_images", 4),
    ("compliance_reports", 3),
    ("training_videos", 1),
    ("vendor_tools", 2),
    ("evidence_locker", 4),
    ("certification_docs", 1),
    ("audit_findings", 3),
    ("chain_of_custody", 4),
    ("support_tickets", 2),
    ("learning_modules", 1),
]
LEVELS = ("Basic", "Standard", "Protected", "Maximum")
BLOCKED = {"archived_usr", "terminated_vendor", "security_breach"}


def check(username, level):
    """Перевірити доступ користувача до ресурсу."""
    user = USERS.get(username)
    if user is None:
        return "DENY (User not found)"
    if username in BLOCKED:
        return "DENY (User is blocked)"
    if not user["active"]:
        return "DENY (Account inactive)"
    if user["clearance"] >= level:
        return "ALLOW"
    return "DENY (Insufficient clearance)"


def run():
    """Вивести ресурси та результати перевірок."""
    for name, level in RESOURCES:
        print(f"{name}: {LEVELS[level - 1]}")
    for username in USERS:
        for name, level in RESOURCES:
            result = check(username, level)
            print(f"user={username} resource={name} -> {result}")
