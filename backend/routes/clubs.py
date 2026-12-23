"""HTTP controllers for clubs."""
from flask import Blueprint
from flask_jwt_extended import jwt_required
from services import clubs as service
from utils.responses import success
from utils.validation import body

clubs_bp = Blueprint("clubs", __name__, url_prefix="/api/clubs")


@clubs_bp.get("")
@jwt_required()
def list_clubs():
    return success(service.browse(), status=200)


@clubs_bp.get("/<int:club_id>")
@jwt_required()
def get_club(club_id):
    return success(service.detail(club_id), status=200)


@clubs_bp.post("")
@jwt_required()
def create_club():
    return success(service.save(body()), status=201)


@clubs_bp.put("/<int:club_id>")
@jwt_required()
def update_club(club_id):
    return success(service.save(body(), club_id), status=200)


@clubs_bp.delete("/<int:club_id>")
@jwt_required()
def delete_club(club_id):
    return success(service.delete(club_id), status=200)


@clubs_bp.post("/<int:club_id>/join")
@jwt_required()
def join_club(club_id):
    return success(service.membership(club_id, True), status=201)


@clubs_bp.delete("/<int:club_id>/leave")
@jwt_required()
def leave_club(club_id):
    return success(service.membership(club_id, False), status=200)


@clubs_bp.get("/<int:club_id>/members")
@jwt_required()
def get_members(club_id):
    return success(service.members(club_id), status=200)
