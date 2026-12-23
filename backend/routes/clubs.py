"""Book club CRUD and membership management."""
from flask import Blueprint
from flask_jwt_extended import jwt_required, current_user
from db import query_one, query_all, execute, commit
from utils.responses import ApiError, success
from utils.security import require_owner
from utils.validation import body, text_field

clubs_bp = Blueprint("clubs", __name__, url_prefix="/api/clubs")
CLUB_SELECT = """
    SELECT c.id, c.name, c.description, c.created_by,
           u.name AS creator_name, c.created_at,
           (SELECT COUNT(*) FROM club_members m WHERE m.club_id=c.id) AS member_count,
           EXISTS(SELECT 1 FROM club_members m WHERE m.club_id=c.id AND m.user_id=%s)
             AS is_member
    FROM clubs c JOIN users u ON u.id=c.created_by
"""


def club_response(club):
    club["is_member"] = bool(club["is_member"])
    return club


def find_club(club_id):
    club = query_one(
        CLUB_SELECT + " WHERE c.id=%s", (current_user["id"], club_id)
    )
    if not club:
        raise ApiError("Book club not found.", 404)
    return club_response(club)


def lock_club(club_id):
    club = query_one("SELECT id, created_by FROM clubs WHERE id=%s FOR UPDATE", (club_id,))
    if not club:
        raise ApiError("Book club not found.", 404)
    return club


def club_values(data):
    return (text_field(data, "name", 100),
            text_field(data, "description", 5000, optional=True))


@clubs_bp.get("")
@jwt_required()
def list_clubs():
    clubs = query_all(CLUB_SELECT + " ORDER BY c.id DESC", (current_user["id"],))
    return success([club_response(club) for club in clubs])


@clubs_bp.get("/<int:club_id>")
@jwt_required()
def get_club(club_id):
    return success(find_club(club_id))


@clubs_bp.post("")
@jwt_required()
def create_club():
    name, description = club_values(body())
    user_id = current_user["id"]
    club_id, _ = execute(
        "INSERT INTO clubs (name, description, created_by) VALUES (%s,%s,%s)",
        (name, description, user_id),
    )
    # A club creator starts as a member of their own club.
    execute("INSERT INTO club_members (club_id,user_id) VALUES (%s,%s)", (club_id, user_id))
    club = find_club(club_id)
    commit()
    return success(club, "Book club created.", 201)


@clubs_bp.put("/<int:club_id>")
@jwt_required()
def update_club(club_id):
    club = lock_club(club_id)
    require_owner(club["created_by"])
    name, description = club_values(body())
    execute("UPDATE clubs SET name=%s, description=%s WHERE id=%s", (name, description, club_id))
    updated = find_club(club_id)
    commit()
    return success(updated, "Book club updated.")


@clubs_bp.delete("/<int:club_id>")
@jwt_required()
def delete_club(club_id):
    club = lock_club(club_id)
    require_owner(club["created_by"])
    execute("DELETE FROM clubs WHERE id=%s", (club_id,))
    commit()
    return success(message="Book club deleted.")


@clubs_bp.post("/<int:club_id>/join")
@jwt_required()
def join_club(club_id):
    lock_club(club_id)
    user_id = current_user["id"]
    if query_one("SELECT id FROM club_members WHERE club_id=%s AND user_id=%s", (club_id, user_id)):
        raise ApiError("You have already joined this club.", 409)
    execute("INSERT INTO club_members (club_id,user_id) VALUES (%s,%s)", (club_id, user_id))
    club = find_club(club_id)
    commit()
    return success(club, "Joined book club.", 201)


@clubs_bp.delete("/<int:club_id>/leave")
@jwt_required()
def leave_club(club_id):
    lock_club(club_id)
    _, affected = execute(
        "DELETE FROM club_members WHERE club_id=%s AND user_id=%s",
        (club_id, current_user["id"]),
    )
    if not affected:
        raise ApiError("You are not a member of this club.", 404)
    club = find_club(club_id)
    commit()
    return success(club, "Left book club.")


@clubs_bp.get("/<int:club_id>/members")
@jwt_required()
def get_members(club_id):
    find_club(club_id)
    members = query_all(
        """SELECT u.id, u.id AS user_id, u.name, m.joined_at
           FROM club_members m JOIN users u ON u.id=m.user_id
           WHERE m.club_id=%s ORDER BY m.joined_at, u.id""",
        (club_id,),
    )
    return success(members)
