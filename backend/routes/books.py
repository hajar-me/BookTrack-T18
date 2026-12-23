"""HTTP controllers for books."""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from services import books as service
from utils.responses import success
from utils.security import admin_required
from utils.validation import body

books_bp = Blueprint("books", __name__, url_prefix="/api/books")


@books_bp.get("")
@jwt_required()
def list_books():
    return success(service.browse(request.args), status=200)


@books_bp.get("/<int:book_id>")
@jwt_required()
def get_book(book_id):
    return success(service.detail(book_id), status=200)


@books_bp.post("")
@admin_required
def create_book():
    return success(service.save(body()), status=201)


@books_bp.put("/<int:book_id>")
@admin_required
def update_book(book_id):
    return success(service.save(body(), book_id), status=200)


@books_bp.delete("/<int:book_id>")
@admin_required
def delete_book(book_id):
    return success(service.delete(book_id), status=200)
