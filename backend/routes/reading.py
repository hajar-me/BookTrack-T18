"""Personal reading records with automatic status and progress."""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, current_user
from db import query_one, query_all, execute, commit
from routes.books import find_book
from utils.responses import ApiError, success
from utils.security import require_owner
from utils.validation import body, int_field, reading_status, progress_percentage

reading_bp = Blueprint("reading", __name__, url_prefix="/api/reading-records")
RECORD_SELECT = """
    SELECT r.id, r.user_id, u.name AS user_name, r.book_id,
           b.title, b.author, b.total_pages, r.pages_read, r.status, r.updated_at
    FROM reading_records r
    JOIN books b ON b.id=r.book_id
    JOIN users u ON u.id=r.user_id
"""


def record_response(record):
    record["progress_percentage"] = progress_percentage(record["pages_read"], record["total_pages"])
    record["status"] = reading_status(record["pages_read"], record["total_pages"])
    return record


def find_record(record_id):
    record = query_one(RECORD_SELECT + " WHERE r.id=%s", (record_id,))
    if not record:
        raise ApiError("Reading record not found.", 404)
    require_owner(record["user_id"])
    return record_response(record)


@reading_bp.get("")
@jwt_required()
def list_records():
    sql = RECORD_SELECT + " WHERE 1=1"
    params = []
    if current_user["role"] != "admin" or request.args.get("scope") == "mine":
        sql += " AND r.user_id=%s"
        params.append(current_user["id"])
    status = request.args.get("status")
    if status:
        if status not in ("not_started", "reading", "completed"):
            raise ApiError("Invalid reading status filter.")
        sql += " AND r.status=%s"
        params.append(status)
    return success([record_response(record) for record in
                    query_all(sql + " ORDER BY r.updated_at DESC, r.id DESC", tuple(params))])


@reading_bp.get("/<int:record_id>")
@jwt_required()
def get_record(record_id):
    return success(find_record(record_id))


@reading_bp.post("")
@jwt_required()
def create_record():
    data = body()
    book_id = int_field(data, "book_id", 1)
    book = find_book(book_id, lock=True)
    pages_read = int_field(data, "pages_read", 0, book["total_pages"], default=0)
    status = reading_status(pages_read, book["total_pages"])
    user_id = current_user["id"]
    if query_one("SELECT id FROM reading_records WHERE user_id=%s AND book_id=%s", (user_id, book_id)):
        raise ApiError("This book is already in your reading tracker.", 409)
    record_id, _ = execute(
        """INSERT INTO reading_records (user_id, book_id, pages_read, status)
           VALUES (%s,%s,%s,%s)""",
        (user_id, book_id, pages_read, status),
    )
    record = find_record(record_id)
    commit()
    return success(record, "Reading record created.", 201)


@reading_bp.put("/<int:record_id>")
@jwt_required()
def update_record(record_id):
    record = find_record(record_id)
    # Lock book before updating reading progress to avoid concurrent page-count changes.
    book = find_book(record["book_id"], lock=True)
    locked = query_one("SELECT id, user_id FROM reading_records WHERE id=%s FOR UPDATE", (record_id,))
    if not locked:
        raise ApiError("Reading record not found.", 404)
    require_owner(locked["user_id"])
    pages_read = int_field(body(), "pages_read", 0, book["total_pages"])
    status = reading_status(pages_read, book["total_pages"])
    execute("UPDATE reading_records SET pages_read=%s, status=%s WHERE id=%s", (pages_read, status, record_id))
    updated = find_record(record_id)
    commit()
    return success(updated, "Reading progress updated.")


@reading_bp.delete("/<int:record_id>")
@jwt_required()
def delete_record(record_id):
    find_record(record_id)
    _, affected = execute("DELETE FROM reading_records WHERE id=%s", (record_id,))
    if not affected:
        raise ApiError("Reading record not found.", 404)
    commit()
    return success(message="Reading record deleted.")
