"""
MatsyaLink — Pytest Configuration & Shared Fixtures
All tests share these fixtures via conftest.py auto-discovery.
"""

import pytest
from app import create_app
from app.config import TestingConfig
from app.extensions import db as _db


@pytest.fixture(scope="session")
def app():
    """Create a test Flask application using in-memory SQLite."""
    application = create_app(TestingConfig)
    with application.app_context():
        _db.create_all()
        yield application
        _db.drop_all()


@pytest.fixture(scope="function")
def client(app):
    """Flask test client for HTTP request simulation."""
    return app.test_client()


@pytest.fixture(scope="function")
def db(app):
    """Database session that rolls back after each test."""
    with app.app_context():
        connection   = _db.engine.connect()
        transaction  = connection.begin()
        session      = _db.session
        yield session
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def fisherman_user(db):
    """A pre-built verified fisherman user for tests."""
    from app.models.user import User, UserProfile
    user = User(
        mobile="+919000000001",
        full_name="Test Fisherman",
        role="fisherman",
        state="Maharashtra",
        district="Ratnagiri",
        is_verified=True,
        is_active=True,
    )
    db.add(user)
    db.flush()
    db.add(UserProfile(user_id=user.id))
    db.commit()
    return user


@pytest.fixture
def official_user(db):
    """A pre-built approved govt official for tests."""
    from app.models.user import User, UserProfile, GovtOfficial
    user = User(
        mobile="+919000000002",
        full_name="Test Official",
        role="govt_official",
        state="Maharashtra",
        district="Ratnagiri",
        is_verified=True,
        is_active=True,
    )
    db.add(user)
    db.flush()
    db.add(UserProfile(user_id=user.id))
    db.add(GovtOfficial(
        user_id=user.id,
        employee_id="EMP001",
        department="Dept of Fisheries",
        designation="DFO",
        district="Ratnagiri",
        state="Maharashtra",
        is_approved=True,
    ))
    db.commit()
    return user


@pytest.fixture
def auth_headers(app, fisherman_user):
    """JWT headers for the test fisherman."""
    with app.app_context():
        from flask_jwt_extended import create_access_token
        token = create_access_token(identity=str(fisherman_user.id))
        return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def official_auth_headers(app, official_user):
    """JWT headers for the test official."""
    with app.app_context():
        from flask_jwt_extended import create_access_token
        token = create_access_token(identity=str(official_user.id))
        return {"Authorization": f"Bearer {token}"}
