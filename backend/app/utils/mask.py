"""PII masking helpers for safe display of resume data."""


def mask_phone(phone: str) -> str:
    if not phone:
        return ""
    digits = "".join(ch for ch in phone if ch.isdigit())
    if len(digits) < 7:
        return "*" * len(phone)
    # Keep the first 3 and last 4 digits, e.g. 138****1234
    return f"{phone[:3]}****{digits[-4:]}"


def mask_email(email: str) -> str:
    if not email or "@" not in email:
        return email
    local, domain = email.split("@", 1)
    visible = local[: min(2, len(local))]
    return f"{visible}***@{domain}"
