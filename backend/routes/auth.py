"""HTTP controllers for auth."""
from flask import Blueprint
from flask_jwt_extended import jwt_required
from services import accounts as service
from utils.responses import success
from utils.security import revoke_current_token
from utils.validation import body

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    return success(service.register(body()), status=201)


@auth_bp.post("/login")
def login():
    return success(service.login(body()), status=200)


@auth_bp.post("/logout")
@jwt_required()
def logout():
    return success(revoke_current_token(), status=200)
