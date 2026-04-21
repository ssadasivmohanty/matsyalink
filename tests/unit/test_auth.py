"""MatsyaLink — Unit Tests: Auth Service"""

import pytest
from app.services.auth_service import register_user


def test_register_new_user(db):
    user = register_user({
        "mobile":    "+919111111111",
        "full_name": "Rajan Surve",
        "role":      "fisherman",
        "state":     "Maharashtra",
        "district":  "Ratnagiri",
    })
    assert user.id is not None
    assert user.mobile == "+919111111111"
    assert user.role == "fisherman"
    assert user.is_verified is False


def test_register_duplicate_mobile(db):
    data = {
        "mobile":    "+919222222222",
        "full_name": "First User",
        "role":      "fisherman",
        "state":     "Maharashtra",
        "district":  "Ratnagiri",
    }
    register_user(data)
    with pytest.raises(ValueError, match="already exists"):
        register_user(data)


def test_register_official_creates_official_record(db):
    user = register_user({
        "mobile":      "+919333333333",
        "full_name":   "Ramesh Patil",
        "role":        "govt_official",
        "state":       "Maharashtra",
        "district":    "Ratnagiri",
        "employee_id": "EMP999",
        "department":  "Dept of Fisheries",
        "designation": "DFO",
    })
    assert user.official_info is not None
    assert user.official_info.employee_id == "EMP999"
    assert user.official_info.is_approved is False
