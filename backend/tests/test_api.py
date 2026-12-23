"""API smoke tests covering all agreed endpoints and common failures."""
import pytest
from app import create_app
from utils.responses import ApiError
from utils.validation import reading_status, progress_percentage, int_field
from utils.security import hash_password, verify_password


def register(client, email="reader@example.test", name="Reader", **extra):
    return client.post("/api/auth/register", json={
        "name": name, "email": email, "password": "Reader123!", **extra
    })


def login(client, email="reader@example.test", password="Reader123!"):
    result = client.post("/api/auth/login", json={"email": email, "password": password})
    assert result.status_code == 200, result.json
    return {"Authorization": "Bearer " + result.json["data"]["token"]}


def reader(client, email="reader@example.test"):
    assert register(client, email).status_code == 201
    return login(client, email)


def admin(client):
    return login(client, "admin@example.test", "AdminTest123!")


def create_book(client, headers):
    result = client.post("/api/books", headers=headers, json={
        "title": "The Hobbit", "author": "J.R.R. Tolkien", "genre": "Fantasy", "total_pages": 300
    })
    assert result.status_code == 201, result.json
    return result.json["data"]["id"]


def create_club(client, headers):
    result = client.post("/api/clubs", headers=headers, json={
        "name": "Weekend Readers", "description": "A test club"
    })
    assert result.status_code == 201, result.json
    assert result.json["data"]["is_member"] is True
    return result.json["data"]["id"]


def test_health(client):
    assert client.get("/api/health").json["success"]
    assert client.get("/api/health/db").json["success"]


def test_route_count():
    app = create_app({"JWT_SECRET_KEY": "test-key-not-for-production-1234567890"})
    routes = [(rule.rule, method) for rule in app.url_map.iter_rules()
              if rule.rule.startswith("/api/") and not rule.rule.startswith("/api/health")
              for method in rule.methods - {"HEAD", "OPTIONS"}]
    assert len(routes) == 24


def test_register_ignores_role(client):
    result = register(client, role="admin")
    assert result.status_code == 201
    assert result.json["data"]["role"] == "user"
    assert "password_hash" not in result.json["data"]


def test_duplicate_registration(client):
    register(client)
    assert register(client).status_code == 409


def test_registration_validation(client):
    assert register(client, email="invalid").status_code == 400
    assert register(client, email="bad@example.test", password="short").status_code == 400


def test_incorrect_login(client):
    register(client)
    result = client.post("/api/auth/login", json={"email": "reader@example.test", "password": "wrong"})
    assert result.status_code == 401


def test_unauthorized_access(client):
    result = client.get("/api/books")
    assert result.status_code == 401
    assert result.json["success"] is False


def test_logout_revocation(client):
    headers = reader(client)
    assert client.post("/api/auth/logout", headers=headers).status_code == 200
    assert client.get("/api/books", headers=headers).status_code == 401


def test_admin_book_crud_and_search(client):
    headers = admin(client)
    book_id = create_book(client, headers)
    assert client.get(f"/api/books/{book_id}", headers=headers).json["data"]["title"] == "The Hobbit"
    assert len(client.get("/api/books?search=Tolkien&genre=Fantasy", headers=headers).json["data"]) == 1
    assert client.get("/api/books?search=unmatched", headers=headers).json["data"] == []
    result = client.put(f"/api/books/{book_id}", headers=headers, json={
        "title": "The Hobbit", "author": "Tolkien", "genre": "Fantasy", "total_pages": 320
    })
    assert result.status_code == 200
    assert result.json["data"]["total_pages"] == 320
    assert client.delete(f"/api/books/{book_id}", headers=headers).status_code == 200
    assert client.get(f"/api/books/{book_id}", headers=headers).status_code == 404


def test_regular_user_cannot_create_book(client):
    headers = reader(client)
    assert client.post("/api/books", headers=headers, json={}).status_code == 403
    assert client.get("/api/admin/users", headers=headers).status_code == 403


def test_club_crud_membership_and_ownership(client):
    owner = reader(client)
    other = reader(client, "other@example.test")
    club_id = create_club(client, owner)
    assert client.get("/api/clubs", headers=other).json["data"][0]["is_member"] is False
    assert client.get(f"/api/clubs/{club_id}", headers=owner).json["data"]["member_count"] == 1
    assert client.post(f"/api/clubs/{club_id}/join", headers=other).status_code == 201
    assert client.post(f"/api/clubs/{club_id}/join", headers=other).status_code == 409
    assert len(client.get(f"/api/clubs/{club_id}/members", headers=other).json["data"]) == 2
    assert client.put(f"/api/clubs/{club_id}", headers=other, json={"name": "No"}).status_code == 403
    assert client.delete(f"/api/clubs/{club_id}", headers=other).status_code == 403
    assert client.delete(f"/api/clubs/{club_id}/leave", headers=other).status_code == 200
    assert client.put(f"/api/clubs/{club_id}", headers=owner, json={"name": "New Name"}).status_code == 200
    assert client.delete(f"/api/clubs/{club_id}", headers=owner).status_code == 200
    assert client.get(f"/api/clubs/{club_id}", headers=owner).status_code == 404


def test_reading_crud_permissions_and_status(client):
    book_id = create_book(client, admin(client))
    headers = reader(client)
    other = reader(client, "other@example.test")
    created = client.post("/api/reading-records", headers=headers, json={
        "book_id": book_id, "pages_read": 90, "user_id": 1, "status": "completed"
    })
    assert created.status_code == 201
    record = created.json["data"]
    assert record["user_id"] != 1
    assert record["status"] == "reading"
    assert record["progress_percentage"] == 30
    record_id = record["id"]
    path = f"/api/reading-records/{record_id}"
    assert client.get(path, headers=headers).status_code == 200
    assert client.get(path, headers=other).status_code == 403
    assert client.put(path, headers=other, json={"pages_read": 1}).status_code == 403
    assert client.delete(path, headers=other).status_code == 403
    assert client.get("/api/reading-records", headers=other).json["data"] == []
    assert client.post("/api/reading-records", headers=headers, json={"book_id": book_id}).status_code == 409
    assert client.put(path, headers=headers, json={"pages_read": 301}).status_code == 400
    completed = client.put(path, headers=headers, json={"pages_read": 300})
    assert completed.json["data"]["status"] == "completed"
    assert len(client.get("/api/reading-records?status=completed", headers=headers).json["data"]) == 1
    assert client.delete(path, headers=headers).status_code == 200


def test_admin_records_and_page_count_constraint(client):
    administrator = admin(client)
    book_id = create_book(client, administrator)
    headers = reader(client)
    record = client.post("/api/reading-records", headers=headers, json={"book_id": book_id, "pages_read": 300}).json["data"]
    path = f"/api/books/{book_id}"
    payload = {"title": "The Hobbit", "author": "Tolkien", "genre": "Fantasy", "total_pages": 250}
    assert client.put(path, headers=administrator, json=payload).status_code == 409
    payload["total_pages"] = 400
    assert client.put(path, headers=administrator, json=payload).status_code == 200
    assert client.get("/api/reading-records?scope=mine", headers=administrator).json["data"] == []
    assert client.get("/api/reading-records?status=reading", headers=administrator).json["data"][0]["id"] == record["id"]
    assert client.delete(path, headers=administrator).status_code == 200
    assert client.get("/api/reading-records", headers=headers).json["data"] == []


def test_admin_user_management(client):
    headers = reader(client)
    administrator = admin(client)
    users = client.get("/api/admin/users", headers=administrator).json["data"]
    assert all("password_hash" not in user for user in users)
    target = next(user["id"] for user in users if user["role"] == "user")
    assert client.delete(f"/api/admin/users/{target}", headers=administrator).status_code == 200
    assert client.get("/api/books", headers=headers).status_code == 401
    assert client.delete("/api/admin/users/1", headers=administrator).status_code == 403


def test_cors(client):
    result = client.get("/api/health", headers={"Origin": "http://127.0.0.1:5500"})
    assert result.headers["Access-Control-Allow-Origin"] == "http://127.0.0.1:5500"


@pytest.mark.parametrize("pages,total,expected", [(0, 100, "not_started"), (40, 100, "reading"), (100, 100, "completed")])
def test_reading_status_unit(pages, total, expected):
    assert reading_status(pages, total) == expected


def test_invalid_reading_status_unit():
    with pytest.raises(ApiError):
        reading_status(101, 100)


def test_progress_percentage_unit():
    assert progress_percentage(1, 3) == 33.33


def test_boolean_is_not_page_count_unit():
    with pytest.raises(ApiError):
        int_field({"pages_read": True}, "pages_read")


def test_password_hash_unit():
    value = hash_password("StrongTestPass!")
    assert value != "StrongTestPass!"
    assert verify_password("StrongTestPass!", value)
    assert not verify_password("WrongPassword!", value)


def test_pagination(client):
    auth = admin(client)
    ids = [create_book(client, auth) for _ in range(3)]
    result = client.get("/api/books?page=2&size=2", headers=auth).json["data"]
    assert result["total"] == 3 and [b["id"] for b in result["items"]] == ids[2:]
    for query in ("size=0", "size=101", "page=abc", "page=-1"):
        assert client.get("/api/books?" + query, headers=auth).status_code == 400


def test_account_update(client):
    auth, regular = admin(client), reader(client)
    path = "/api/admin/users/2"
    data = {"name": "New", "email": "new@example.test"}
    assert client.put(path, headers=regular, json=data).status_code == 403
    assert client.put(path, headers=auth, json=dict(data, role="admin")).status_code == 400
    assert client.put(path, headers=auth, json=dict(data, email="admin@example.test")).status_code == 409
    updated = client.put(path, headers=auth, json=data)
    assert updated.status_code == 200 and updated.json["data"]["role"] == "user"
    assert login(client, data["email"])


def test_all_protected_routes_require_login(client):
    endpoints = [r for r in client.application.url_map.iter_rules()
                 if r.rule.startswith("/api/") and not r.rule.startswith("/api/health")
                 and r.rule not in ("/api/auth/login", "/api/auth/register")]
    assert len(endpoints) == 22
    import re
    for route in endpoints:
        path = re.sub(r"<int:\w+>", "1", route.rule)
        for method in route.methods - {"OPTIONS", "HEAD"}:
            response = client.open(path, method=method, json={})
            assert response.status_code == 401 and response.json["success"] is False


def test_duplicate_email_different_case(client):
    first = register(client, email="hajar@example.test")
    assert first.status_code == 201

    second = register(client, email="HAJAR@example.test")
    assert second.status_code == 409