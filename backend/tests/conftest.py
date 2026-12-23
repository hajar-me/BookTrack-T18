"""Isolated API tests with a local SQLite test adapter.

Production remains MySQL/PyMySQL. This adapter exercises Flask/JWT/SQL
behavior, but does not validate MySQL-specific locking or server settings.
"""
import sqlite3
import sys
from pathlib import Path
import pytest
import pymysql
from flask import g

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import db
from app import create_app
from utils import security

TEST_SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE users (
 id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
 password_hash TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'user',
 created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE books (
 id INTEGER PRIMARY KEY, title TEXT NOT NULL, author TEXT NOT NULL, genre TEXT NOT NULL,
 total_pages INTEGER NOT NULL CHECK(total_pages>0), created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE clubs (
 id INTEGER PRIMARY KEY, name TEXT NOT NULL, description TEXT, created_by INTEGER NOT NULL
 REFERENCES users(id) ON DELETE CASCADE, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE club_members (
 id INTEGER PRIMARY KEY, club_id INTEGER NOT NULL REFERENCES clubs(id) ON DELETE CASCADE,
 user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 joined_at TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(club_id,user_id));
CREATE TABLE reading_records (
 id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 book_id INTEGER NOT NULL REFERENCES books(id) ON DELETE CASCADE,
 pages_read INTEGER NOT NULL DEFAULT 0 CHECK(pages_read>=0),
 status TEXT NOT NULL DEFAULT 'not_started', updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
 UNIQUE(user_id,book_id));
"""


class CursorAdapter:
    def __init__(self, connection):
        self.cursor = connection.cursor()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.cursor.close()

    def execute(self, sql, params=()):
        # Translate only placeholder and locking syntax for isolated tests.
        try:
            self.cursor.execute(sql.replace("%s", "?").replace(" FOR UPDATE", ""), params)
        except sqlite3.IntegrityError as exc:
            raise pymysql.err.IntegrityError(1062, str(exc)) from exc

    def fetchone(self):
        row = self.cursor.fetchone()
        return dict(row) if row is not None else None

    def fetchall(self):
        return [dict(row) for row in self.cursor.fetchall()]

    @property
    def lastrowid(self):
        return self.cursor.lastrowid

    @property
    def rowcount(self):
        return self.cursor.rowcount


class ConnectionAdapter:
    def __init__(self, connection):
        self.connection = connection

    def cursor(self):
        return CursorAdapter(self.connection)

    def commit(self):
        self.connection.commit()

    def close(self):
        # A request failure must not retain uncommitted writes.
        self.connection.rollback()


@pytest.fixture
def client(monkeypatch):
    connection = sqlite3.connect(":memory:")
    connection.row_factory = sqlite3.Row
    connection.executescript(TEST_SCHEMA)
    # Test-only cost reduction; actual application keeps bcrypt's defaults.
    original_gensalt = security.bcrypt.gensalt
    monkeypatch.setattr(security.bcrypt, "gensalt", lambda: original_gensalt(rounds=4))
    connection.execute(
        "INSERT INTO users (name,email,password_hash,role) VALUES (?,?,?,?)",
        ("Admin", "admin@example.test", security.hash_password("AdminTest123!"), "admin"),
    )
    connection.commit()

    def test_db():
        if "db" not in g:
            g.db = ConnectionAdapter(connection)
        return g.db

    monkeypatch.setattr(db, "get_db", test_db)
    app = create_app({"TESTING": True, "JWT_SECRET_KEY": "test-key-not-for-production-1234567890"})
    with app.test_client() as test_client:
        yield test_client
    connection.close()
