"""HTTP controllers for admin."""
from flask import Blueprint
from services import accounts as service
from utils.responses import success
from utils.security import admin_required
from utils.validation import body

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.get("/users")
@admin_required
def list_users():
    return success(service.users(), status=200)


@admin_bp.delete("/users/<int:user_id>")
@admin_required
def delete_user(user_id):
    return success(service.delete(user_id), status=200)


@admin_bp.put("/users/<int:user_id>")
@admin_required
def edit_user(user_id):
    return success(service.edit(user_id, body()), status=200)
