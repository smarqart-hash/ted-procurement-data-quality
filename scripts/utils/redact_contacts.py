"""Contact-detail redaction for published entity mappings.

TED name fields (CAE_NAME, WIN_NAME) occasionally embed contact details: e-mail
addresses, phone/fax numbers and named contact persons ("Herr X", "z. Hd. Y").
Published entity mappings must not carry these, so both the mapping keys and the
canonical labels are redacted with the same deterministic function, and lookups
apply the function to the incoming name before matching.
"""

from __future__ import annotations

import re

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
CONTACT_RE = re.compile(
    r"\b(?:Herrn?|Frau|Hr\.|Fr\.|z\.\s?Hd\.|z\.H\.|zu Händen|Ansprechpartner(?:in)?)\b[^,;/()]*"
)
PHONE_RE = re.compile(r"(?:\+49|\b0\d{2,5})[\s/.-]?\d{2,}[\s/.-]?\d{2,}")


def redact_contact_details(name: str) -> str:
    """Replace e-mail addresses, contact persons and phone numbers in a name string.

    Idempotent: names without contact details are returned unchanged, so the function
    can be applied to both the mapping keys and the names being looked up.
    """
    if not isinstance(name, str):
        return name
    out = EMAIL_RE.sub("<email>", name)
    out = CONTACT_RE.sub("<contact>", out)
    out = PHONE_RE.sub("<phone>", out)
    return out


def contains_contact_details(name: str) -> bool:
    """True if the string still carries an e-mail address, contact person or phone number."""
    if not isinstance(name, str):
        return False
    return bool(EMAIL_RE.search(name) or CONTACT_RE.search(name) or PHONE_RE.search(name))
