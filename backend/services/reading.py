from flask_jwt_extended import current_user
import repository as repo
from models import Record, Book, User
from services.common import fields, required
from utils.responses import ApiError
from utils.security import require_owner
from utils.validation import int_field, reading_status, progress_percentage


def describe(row, book, name):
    item = fields(row, "id user_id book_id pages_read updated_at")
    item.update(fields(book, "title author total_pages"), user_name=name,
                progress_percentage=progress_percentage(row.pages_read, book.total_pages),
                status=reading_status(row.pages_read, book.total_pages))
    return item


def browse(args):
    owner = current_user["id"]
    if current_user["role"] == "admin" and args.get("scope") != "mine":
        owner = None
    status = args.get("status")
    if status and status not in ("not_started", "reading", "completed"):
        raise ApiError("Invalid reading status filter.")
    rows = (describe(*values) for values in repo.records(owner))
    return [row for row in rows if not status or row["status"] == status]


def owned(key, lock=False):
    row = required(Record, key, lock)
    require_owner(row.user_id)
    return row


def detail(key):
    row = owned(key)
    return describe(row, required(Book, row.book_id), required(User, row.user_id).name)


def save(data, key=None):
    book_id = owned(key).book_id if key is not None else int_field(data, "book_id", 1)
    # Lock the book first so a page-count edit cannot invalidate this update.
    book = required(Book, book_id, True)
    uid = current_user["id"]
    if key is None:
        if repo.find(Record, user_id=uid, book_id=book_id):
            raise ApiError("This book is already in your reading tracker.", 409)
        row = Record(user_id=uid, book_id=book_id)
    else:
        row = owned(key, True)
    row.pages_read = int_field(data, "pages_read", 0, book.total_pages, default=0 if key is None else None)
    repo.add(row)
    repo.sync_legacy(row.id, reading_status(row.pages_read, book.total_pages))
    result = detail(row.id)
    repo.commit()
    return result


def delete(key):
    repo.remove(owned(key, True))
    repo.commit()
