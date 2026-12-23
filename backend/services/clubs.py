from flask_jwt_extended import current_user
import repository as repo
from models import Club, Member
from services.common import fields, required
from utils.responses import ApiError
from utils.security import require_owner
from utils.validation import text_field


def browse(key=None):
    return [dict(fields(club, "id name description created_by created_at"),
                 creator_name=name, member_count=count, is_member=bool(joined))
            for club, name, count, joined in repo.clubs(current_user["id"], key)]


def detail(key):
    rows = browse(key)
    if not rows:
        raise ApiError("Book club not found.", 404)
    return rows[0]


def save(data, key=None):
    uid = current_user["id"]
    club = Club(created_by=uid) if key is None else required(Club, key, True)
    require_owner(club.created_by)
    club.name = text_field(data, "name", 100)
    club.description = text_field(data, "description", 5000, optional=True)
    repo.add(club)
    if key is None:
        repo.add(Member(club_id=club.id, user_id=uid))
    result = detail(club.id)
    repo.commit()
    return result


def delete(key):
    club = required(Club, key, True)
    require_owner(club.created_by)
    repo.remove(club)
    repo.commit()


def membership(key, join):
    required(Club, key, True)
    uid = current_user["id"]
    member = repo.find(Member, club_id=key, user_id=uid)
    if join:
        if member:
            raise ApiError("You have already joined this club.", 409)
        repo.add(Member(club_id=key, user_id=uid))
    else:
        if not member:
            raise ApiError("You are not a member of this club.", 404)
        repo.remove(member)
    result = detail(key)
    repo.commit()
    return result


def members(key):
    required(Club, key)
    return [dict(id=m.user_id, user_id=m.user_id, name=name, joined_at=m.joined_at)
            for m, name in repo.members(key)]
