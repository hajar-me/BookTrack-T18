"""Consistent JSON responses for the frontend."""
from datetime import date, datetime
from decimal import Decimal
from flask import jsonify


class ApiError(Exception):
    def __init__(self, message, status=400):
        self.message = message
        self.status = status


def json_ready(value):
    if isinstance(value, dict):
        return {key: json_ready(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_ready(item) for item in value]
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return float(value)
    return value


def success(data=None, message="Operation successful", status=200):
    return jsonify(success=True, message=message,
                   data=json_ready({} if data is None else data)), status


def error(message, status=400):
    return jsonify(success=False, message=message), status
