"""One MySQL connection per Flask request, closed automatically."""
import pymysql
from flask import current_app, g


def get_db():
    if "db" not in g:
        cfg = current_app.config
        g.db = pymysql.connect(
            host=cfg["DB_HOST"], port=cfg["DB_PORT"],
            user=cfg["DB_USER"], password=cfg["DB_PASSWORD"],
            database=cfg["DB_NAME"], charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=False, connect_timeout=5,
            init_command="SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED",
            read_timeout=10, write_timeout=10,
        )
    return g.db


def close_db(_error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def query_one(sql, params=()):
    with get_db().cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.fetchone()


def query_all(sql, params=()):
    with get_db().cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.fetchall()


def execute(sql, params=()):
    """Execute a parameterized write; caller commits the transaction."""
    with get_db().cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.lastrowid, cursor.rowcount


def commit():
    get_db().commit()
