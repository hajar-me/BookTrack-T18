"""SQLAlchemy mappings. The MySQL DDL is maintained in database/schema.sql."""
from sqlalchemy import (Column, Integer, String, Text, DateTime, ForeignKey,
                        UniqueConstraint, CheckConstraint, func)
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(16), nullable=False, default="user")
    created_at = Column(DateTime, server_default=func.now())


class Book(Base):
    __tablename__ = "books"
    __table_args__ = (CheckConstraint("total_pages > 0"),)
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    author = Column(String(100), nullable=False)
    genre = Column(String(100), nullable=False)
    total_pages = Column(Integer, nullable=False)
    created_at = Column(DateTime, server_default=func.now())


class Club(Base):
    __tablename__ = "clubs"
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    description = Column(Text)
    created_by = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, server_default=func.now())


class Member(Base):
    __tablename__ = "club_members"
    __table_args__ = (UniqueConstraint("club_id", "user_id"),)
    id = Column(Integer, primary_key=True)
    club_id = Column(Integer, ForeignKey("clubs.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    joined_at = Column(DateTime, server_default=func.now())


class Record(Base):
    __tablename__ = "reading_records"
    __table_args__ = (UniqueConstraint("user_id", "book_id"), CheckConstraint("pages_read >= 0"))
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    book_id = Column(Integer, ForeignKey("books.id", ondelete="CASCADE"), nullable=False)
    pages_read = Column(Integer, nullable=False, default=0)
    status = Column(String(16), nullable=False, default="not_started")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
