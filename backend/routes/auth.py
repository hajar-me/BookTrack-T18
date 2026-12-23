"""Registration, login and token revocation."""
from flask import Blueprint
from flask_jwt_extended import create_access_token, jwt_required
from db import query_one, execute, commit
from utils.responses import ApiError, success
from utils.security import hash_password, verify_password, revoke_current_token
from utils.validation import body, text_field, email_field, password_field

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    data = body()
    name = text_field(data, "name", 100)
    email = email_field(data)
    password = password_field(data, registration=True)
    if query_one("SELECT id FROM users WHERE email=%s", (email,)):
        raise ApiError("Email address is already registered.", 409)
    # Ignore any client-supplied role; registration always creates a regular user.
    user_id, _ = execute(
        "INSERT INTO users (name, email, password_hash, role) VALUES (%s,%s,%s,'user')",
        (name, email, hash_password(password)),
    )
    commit()
    return success(
        {"id": user_id, "name": name, "email": email, "role": "user"},
        "Registration successful.", 201,
    )


@auth_bp.post("/login")
def login():
    data = body()
    email = email_field(data)
    password = password_field(data)
    user = query_one(
        "SELECT id, name, email, password_hash, role FROM users WHERE email=%s",
        (email,),
    )
    if not user or not verify_password(password, user["password_hash"]):
        raise ApiError("Incorrect email or password.", 401)
    user.pop("password_hash")
    token = create_access_token(identity=str(user["id"]))
    return success({"token": token, "user": user}, "Login successful.")


@auth_bp.post("/logout")
@jwt_required()
def logout():
    revoke_current_token()
    return success(message="Logout successful.")
