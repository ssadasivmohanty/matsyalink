"""MatsyaLink — Input Validation Helpers"""

import re

MOBILE_RE = re.compile(r"^\+91[6-9]\d{9}$")


def validate_mobile(mobile: str) -> bool:
    """Validate Indian mobile number in +91XXXXXXXXXX format."""
    return bool(MOBILE_RE.match(mobile))


def validate_role(role: str) -> bool:
    valid = {"fisherman", "fish_farmer", "govt_official", "market_vendor", "admin"}
    return role in valid


def validate_language(lang: str) -> bool:
    valid = {"en", "hi", "mr", "ta", "bn", "te"}
    return lang in valid
