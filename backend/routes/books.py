"""Book catalog and administrator CRUD operations."""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from db import query_one, query_all, execute, commit
from utils.responses import ApiError, success
from utils.security import admin_required
from utils.validation import body, text_field, int_field

books_bp = Blueprint("books", __name__, url_prefix="/api/books")
FIELDS = "id, title, author, genre, total_pages, created_at"


def find_book(book_id, lock=False):
    sql = f"SELECT {FIELDS} FROM books WHERE id=%s"
    if lock:
        sql += " FOR UPDATE"
    book = query_one(sql, (book_id,))
    if not book:
        raise ApiError("Book not found.", 404)
    return book


def book_values(data):
    return (
        text_field(data, "title", 200), text_field(data, "author", 100),
        text_field(data, "genre", 100), int_field(data, "total_pages", 1),
    )


@books_bp.get("")
@jwt_required()
def list_books():
    search = request.args.get("search", "").strip()
    genre = request.args.get("genre", "").strip()
    sql = f"SELECT {FIELDS} FROM books WHERE 1=1"
    params = []
    if search:
        sql += " AND (title LIKE %s OR author LIKE %s OR genre LIKE %s)"
        term = f"%{search}%"
        params.extend([term, term, term])
    if genre:
        sql += " AND genre=%s"
        params.append(genre)
    return success(query_all(sql + " ORDER BY title, id", tuple(params)))


@books_bp.get("/<int:book_id>")
@jwt_required()
def get_book(book_id):
    return success(find_book(book_id))


@books_bp.post("")
@admin_required
def create_book():
    book_id, _ = execute(
        "INSERT INTO books (title, author, genre, total_pages) VALUES (%s,%s,%s,%s)",
        book_values(body()),
    )
    book = find_book(book_id)
    commit()
    return success(book, "Book created.", 201)


@books_bp.put("/<int:book_id>")
@admin_required
def update_book(book_id):
    find_book(book_id, lock=True)
    title, author, genre, pages = book_values(body())
    # Do not let a page-count change invalidate existing reading records.
    largest = query_one(
        "SELECT MAX(pages_read) AS max_pages FROM reading_records WHERE book_id=%s",
        (book_id,),
    )["max_pages"]
    if largest is not None and pages < largest:
        raise ApiError("Total pages cannot be less than existing reading progress.", 409)
    execute(
        "UPDATE books SET title=%s, author=%s, genre=%s, total_pages=%s WHERE id=%s",
        (title, author, genre, pages, book_id),
    )
    execute(
        """UPDATE reading_records SET status=CASE
           WHEN pages_read=0 THEN 'not_started'
           WHEN pages_read=%s THEN 'completed' ELSE 'reading' END
           WHERE book_id=%s""",
        (pages, book_id),
    )
    book = find_book(book_id)
    commit()
    return success(book, "Book updated.")


@books_bp.delete("/<int:book_id>")
@admin_required
def delete_book(book_id):
    find_book(book_id, lock=True)
    # Related reading records are removed by the agreed ON DELETE CASCADE.
    execute("DELETE FROM books WHERE id=%s", (book_id,))
    commit()
    return success(message="Book deleted.")
