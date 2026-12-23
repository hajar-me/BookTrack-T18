"""Isolated test data. No live MySQL credentials required."""
import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import create_app
from models import Base, User
from utils import security
import repository as repo


@pytest.fixture
def client(monkeypatch):
    salt = security.bcrypt.gensalt
    monkeypatch.setattr(security.bcrypt, "gensalt", lambda: salt(rounds=4))
    app = create_app({"TESTING": True, "TEST_SQLITE": True,
                      "JWT_SECRET_KEY": "test-key-not-for-production-1234567890"})
    engine = app.extensions["engine"]
    Base.metadata.create_all(engine)
    with app.app_context():
        repo.add(User(name="Admin", email="admin@example.test",
                      password_hash=security.hash_password("AdminTest123!"), role="admin"))
        repo.commit()
    yield app.test_client()
    engine.dispose()
