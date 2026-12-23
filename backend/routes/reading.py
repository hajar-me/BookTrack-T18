"""HTTP controllers for reading."""
from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from services import reading as service
from utils.responses import success
from utils.validation import body

reading_bp = Blueprint("reading", __name__, url_prefix="/api/reading-records")


@reading_bp.get("")
@jwt_required()
def list_records():
    return success(service.browse(request.args), status=200)


@reading_bp.get("/<int:record_id>")
@jwt_required()
def get_record(record_id):
    return success(service.detail(record_id), status=200)


@reading_bp.post("")
@jwt_required()
def create_record():
    return success(service.save(body()), status=201)


@reading_bp.put("/<int:record_id>")
@jwt_required()
def update_record(record_id):
    return success(service.save(body(), record_id), status=200)


@reading_bp.delete("/<int:record_id>")
@jwt_required()
def delete_record(record_id):
    return success(service.delete(record_id), status=200)
