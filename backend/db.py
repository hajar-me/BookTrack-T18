"""Flask request-scoped transactions with a shared pool."""
from flask import current_app, g
from sqlalchemy import create_engine, URL, event
from sqlalchemy.orm import Session


def configure(app):
    c = app.config
    if c.get("TESTING") and c.get("TEST_SQLITE"):
        engine = create_engine("sqlite://")
        @event.listens_for(engine, "connect")
        def foreign_keys(connection, _):
            connection.execute("PRAGMA foreign_keys=ON")
    else:
        url = URL.create("mysql+pymysql", username=c["DB_USER"], password=c["DB_PASSWORD"],
                         host=c["DB_HOST"], port=c["DB_PORT"], database=c["DB_NAME"],
                         query={"charset": "utf8mb4"})
        engine = create_engine(url, pool_pre_ping=True, isolation_level="READ COMMITTED",
                               connect_args={"connect_timeout": 5, "read_timeout": 10, "write_timeout": 10})
    app.extensions["engine"] = engine


def session():
    if "db" not in g:
        g.db = Session(current_app.extensions["engine"])
    return g.db


def close_db(_error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()  # Rolls back any uncommitted changes on errors.
