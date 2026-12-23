"""Password hashing, JWT and authorization helpers."""
from functools import wraps
import time
import bcrypt
from flask import current_app
from flask_jwt_extended import (
    JWTManager, current_user, jwt_required, get_jwt
)
from repository import get
from models import User
from utils.responses import ApiError, error

jwt = JWTManager()


def hash_password(password):
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password, password_hash):
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except (ValueError, TypeError, AttributeError):
        return False


@jwt.user_lookup_loader
def find_user(_header, payload):
    try:
        user_id = int(payload["sub"])
    except (ValueError, TypeError, KeyError):
        return None
    # Current DB role is authoritative, not the role stored in the token.
    user = get(User, user_id)
    return {k: getattr(user, k) for k in ("id", "name", "email", "role")} if user else None


@jwt.user_lookup_error_loader
def missing_user(_header, _payload):
    return error("User account no longer exists.", 401)


@jwt.unauthorized_loader
def missing_token(_reason):
    return error("Authentication required.", 401)


@jwt.invalid_token_loader
def invalid_token(_reason):
    return error("Invalid authentication token.", 401)


@jwt.expired_token_loader
def expired_token(_header, _payload):
    return error("Authentication token has expired.", 401)


@jwt.revoked_token_loader
def revoked_token(_header, _payload):
    return error("This token has been logged out.", 401)


@jwt.token_in_blocklist_loader
def check_revoked(_header, payload):
    blocklist = current_app.extensions["booktrack_blocklist"]
    return blocklist.get(payload["jti"], 0) > time.time()


def revoke_current_token():
    payload = get_jwt()
    blocklist = current_app.extensions["booktrack_blocklist"]
    now = time.time()
    # Discard expired entries on logout; small local-demo memory store.
    for token_id, expiry in list(blocklist.items()):
        if expiry <= now:
            blocklist.pop(token_id, None)
    blocklist[payload["jti"]] = payload["exp"]


def admin_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapped(*args, **kwargs):
        if current_user["role"] != "admin":
            raise ApiError("Administrator access required.", 403)
        return fn(*args, **kwargs)
    return wrapped


def require_owner(user_id):
    if current_user["role"] != "admin" and current_user["id"] != user_id:
        raise ApiError("You do not have permission to change this resource.", 403)
