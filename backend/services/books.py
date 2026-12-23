import repository as repo
from models import Book
from services.common import fields, required
from utils.responses import ApiError
from utils.validation import text_field, int_field, reading_status


def describe(book):
    return fields(book, "id title author genre total_pages created_at")


def browse(args):
    page, size = None, 10
    if "page" in args or "size" in args:
        try:
            page, size = int(args.get("page", 1)), int(args.get("size", 10))
            if not (1 <= page <= 1000000 and 1 <= size <= 100):
                raise ValueError()
        except ValueError:
            raise ApiError("Use a positive page number and a size from 1 to 100.")
    rows, total = repo.catalogue(args.get("search", "").strip(), args.get("genre", "").strip(), page, size)
    items = [describe(row) for row in rows]
    if page is None:
        return items
    return dict(items=items, page=page, size=size, total=total)


def detail(key):
    return describe(required(Book, key))


def save(data, key=None):
    book = required(Book, key, True) if key is not None else Book()
    pages = int_field(data, "total_pages", 1)
    if key is not None:
        for record in repo.book_records(key):
            if record.pages_read > pages:
                raise ApiError("Total pages cannot be less than existing reading progress.", 409)
            repo.sync_legacy(record.id, reading_status(record.pages_read, pages))
    book.title = text_field(data, "title", 200)
    book.author = text_field(data, "author", 100)
    book.genre = text_field(data, "genre", 100)
    book.total_pages = pages
    result = describe(repo.add(book))
    repo.commit()
    return result


def delete(key):
    repo.remove(required(Book, key, True))
    repo.commit()
