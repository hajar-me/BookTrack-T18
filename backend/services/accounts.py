from flask_jwt_extended import create_access_token, current_user
import repository as repo
from models import User
from services.common import fields, required
from utils.responses import ApiError
from utils.security import hash_password, verify_password
from utils.validation import text_field, email_field, password_field


def profile(data):
    return text_field(data, "name", 100), email_field(data)


def register(data):
    name, email = profile(data)
    password = password_field(data, registration=True)
    if repo.find(User, email=email):
        raise ApiError("Email address is already registered.", 409)
    user = repo.add(User(name=name, email=email, password_hash=hash_password(password), role="user"))
    result = fields(user, "id name email role")
    repo.commit()
    return result


def login(data):
    email, password = email_field(data), password_field(data)
    user = repo.find(User, email=email)
    if not user or not verify_password(password, user.password_hash):
        raise ApiError("Incorrect email or password.", 401)
    return dict(token=create_access_token(identity=str(user.id)), user=fields(user, "id name email role"))


def users():
    return [fields(u, "id name email role created_at") for u in repo.users()]


def edit(key, data):
    user = required(User, key, True)
    if set(data) - {"name", "email"}:
        raise ApiError("Only name and email can be edited.")
    user.name, user.email = profile(data)
    result = fields(user, "id name email role created_at")
    repo.commit()
    return result


def delete(key):
    if key == current_user["id"]:
        raise ApiError("You cannot delete your own administrator account.", 403)
    repo.remove(required(User, key, True))
    repo.commit()
