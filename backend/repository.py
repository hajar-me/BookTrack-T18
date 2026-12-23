"""Database operations. Services decide ownership and transaction boundaries."""
from sqlalchemy import select, func, or_
from db import session
from models import User, Book, Club, Member, Record


def get(model, key, lock=False):
    return session().get(model, key, with_for_update=lock, populate_existing=lock)


def find(model, **fields):
    return session().scalar(select(model).filter_by(**fields))


def add(row):
    session().add(row)
    session().flush()
    return row


def remove(row):
    session().delete(row)


def commit():
    session().commit()


def check_tables():
    for model in (User, Book, Club, Member, Record):
        session().execute(select(model.id).limit(1))


def users():
    return session().scalars(select(User).order_by(User.id))


def catalogue(search, genre, page, size):
    query = select(Book)
    if search:
        query = query.where(or_(*(c.contains(search, autoescape=True)
                                  for c in (Book.title, Book.author, Book.genre))))
    if genre:
        query = query.where(Book.genre == genre)
    total = session().scalar(select(func.count()).select_from(query.subquery()))
    query = query.order_by(Book.title, Book.id)
    if page:
        query = query.offset((page - 1) * size).limit(size)
    return session().scalars(query).all(), total


def book_records(key):
    return session().scalars(select(Record).where(Record.book_id == key).with_for_update()).all()


def records(owner):
    query = select(Record, Book, User.name).join(Book, Book.id == Record.book_id).join(User, User.id == Record.user_id)
    if owner is not None:
        query = query.where(Record.user_id == owner)
    return session().execute(query.order_by(Record.updated_at.desc(), Record.id.desc()))


def clubs(viewer, key=None):
    count = select(func.count(Member.id)).where(Member.club_id == Club.id).scalar_subquery()
    joined = select(Member.id).where(Member.club_id == Club.id, Member.user_id == viewer).exists()
    query = select(Club, User.name, count, joined).join(User, User.id == Club.created_by)
    if key is not None:
        query = query.where(Club.id == key)
    return session().execute(query.order_by(Club.id.desc()))


def members(key):
    return session().execute(select(Member, User.name).join(User).where(
        Member.club_id == key).order_by(Member.joined_at, Member.id))


def sync_legacy(key, status):
    """Keep the former status column correct on existing XAMPP installations."""
    from sqlalchemy import inspect, text
    engine = session().get_bind()
    if engine.dialect.name != "mysql":
        return
    columns = inspect(session().connection()).get_columns("reading_records")
    if any(field["name"] == "status" for field in columns):
        session().execute(text("UPDATE reading_records SET status=:value WHERE id=:key"),
                          {"value": status, "key": key})
