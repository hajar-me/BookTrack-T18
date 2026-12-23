"""Small reusable validation functions."""
import re
from flask import request
from utils.responses import ApiError

MAX_INT = 2147483647


def body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise ApiError("Request body must be a JSON object.")
    return data


def text_field(data, key, max_length, optional=False, default=""):
    value = data.get(key, default if optional else None)
    if not isinstance(value, str):
        raise ApiError(f"{key} must be text.")
    value = value.strip()
    if not optional and not value:
        raise ApiError(f"{key} is required.")
    if len(value) > max_length:
        raise ApiError(f"{key} must not exceed {max_length} characters.")
    return value


def int_field(data, key, minimum=0, maximum=MAX_INT, default=None):
    value = data.get(key, default)
    # bool is an int subclass; reject it as input.
    if type(value) is not int or not minimum <= value <= maximum:
        raise ApiError(f"{key} must be an integer from {minimum} to {maximum}.")
    return value


def email_field(data):
    email = text_field(data, "email", 100).lower()
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        raise ApiError("Enter a valid email address.")
    return email


def password_field(data, registration=False):
    password = data.get("password")
    if not isinstance(password, str) or not password:
        raise ApiError("Password is required.")
    if len(password.encode("utf-8")) > 72:
        raise ApiError("Password must not exceed 72 UTF-8 bytes.")
    if registration and len(password) < 8:
        raise ApiError("Password must contain at least 8 characters.")
    return password


def reading_status(pages_read, total_pages):
    if total_pages <= 0 or not 0 <= pages_read <= total_pages:
        raise ApiError("Pages read must be between 0 and the book's total pages.")
    if pages_read == 0:
        return "not_started"
    if pages_read == total_pages:
        return "completed"
    return "reading"


def progress_percentage(pages_read, total_pages):
    reading_status(pages_read, total_pages)
    return round(pages_read / total_pages * 100, 2)
