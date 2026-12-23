"""Administrator-only user management."""
from flask import Blueprint
from flask_jwt_extended import current_user
from db import query_all, query_one, execute, commit
from utils.responses import ApiError, success
from utils.security import admin_required

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.get("/users")
@admin_required
def list_users():
    return success(query_all(
        "SELECT id, name, email, role, created_at FROM users ORDER BY id"
    ))


@admin_bp.delete("/users/<int:user_id>")
@admin_required
def delete_user(user_id):
    if user_id == current_user["id"]:
        raise ApiError("You cannot delete your own administrator account.", 403)
    if not query_one("SELECT id FROM users WHERE id=%s FOR UPDATE", (user_id,)):
        raise ApiError("User not found.", 404)
    execute("DELETE FROM users WHERE id=%s", (user_id,))
    commit()
    return success(message="User deleted.")
