# BookTrack API contract — for all four team members

Base URL: `http://localhost:5000/api`. All 24 agreed business routes are
implemented; two separate health-check URLs were added for setup.

## Requests and responses

JSON requests with a body use `Content-Type: application/json`.
Protected requests use `Authorization: Bearer <token>`.
Registration and login are public. Login returns `data.token` and `data.user`.
Store the token in sessionStorage for the local demo, clear it on logout, and
redirect to login if a request returns HTTP 401.

Every successful response:
```json
{"success": true, "message": "Operation successful", "data": {}}
```
List responses put an array in data. Single resource responses use an object.
Errors:
```json
{"success": false, "message": "Error description"}
```
Status codes: 200 success, 201 creation, 400 invalid input, 401 authentication,
403 permission, 404 missing resource, 409 conflict, 500 server/database error.
Unexpected HTTP errors also use JSON. Numeric fields must be JSON numbers (not
strings or booleans); amounts of pages must be integers. Date/time fields are
ISO-format strings from the database.

## Exact endpoint table

| # | Method | Path (after /api) | Permissions | Body / query |
|---:|---|---|---|---|
| 1 | POST | /auth/register | Public | name, email, password |
| 2 | POST | /auth/login | Public | email, password |
| 3 | POST | /auth/logout | Authenticated | None |
| 4 | GET | /books | Authenticated | search, genre, page, size (optional) |
| 5 | GET | /books/:id | Authenticated | None |
| 6 | POST | /books | Admin | title, author, genre, total_pages |
| 7 | PUT | /books/:id | Admin | title, author, genre, total_pages |
| 8 | DELETE | /books/:id | Admin | None |
| 9 | GET | /clubs | Authenticated | None |
| 10 | GET | /clubs/:id | Authenticated | None |
| 11 | POST | /clubs | Authenticated | name, description |
| 12 | PUT | /clubs/:id | Creator/admin | name, description |
| 13 | DELETE | /clubs/:id | Creator/admin | None |
| 14 | POST | /clubs/:id/join | Authenticated | None |
| 15 | DELETE | /clubs/:id/leave | Authenticated | None |
| 16 | GET | /clubs/:id/members | Authenticated | None |
| 17 | GET | /reading-records | Owner/admin | status, scope=mine (optional query) |
| 18 | GET | /reading-records/:id | Owner/admin | None |
| 19 | POST | /reading-records | Authenticated | book_id, pages_read (default 0) |
| 20 | PUT | /reading-records/:id | Owner/admin | pages_read |
| 21 | DELETE | /reading-records/:id | Owner/admin | None |
| 22 | GET | /admin/users | Admin | None |
| 23 | DELETE | /admin/users/:id | Admin | None |
| 24 | PUT | /admin/users/:id | Admin | name, email |

Replace :id with the real numeric ID. No trailing slash is needed. Example:
GET /api/books?search=python&genre=Technology

## Authentication payloads

Register:
```json
{"name":"Example User","email":"user@example.com","password":"Example123!"}
```
Register response data: id, name, email, role. The role is always user.
Passwords must be at least 8 characters and no more than 72 UTF-8 bytes.
Login:
```json
{"email":"user@example.com","password":"Example123!"}
```
Login response:
```json
{"success":true,"message":"Login successful.","data":{"token":"JWT_TOKEN","user":{"id":2,"name":"Example User","email":"user@example.com","role":"user"}}}
```
Logout revokes the access token; the browser must clear token/user storage.
No password_hash is ever returned.

## Books

POST and PUT use the complete editable fields:
```json
{"title":"Atomic Habits","author":"James Clear","genre":"Self-help","total_pages":320}
```
Response data: id, title, author, genre, total_pages, created_at.
Search matches title, author or genre. Genre filter uses an exact genre value
(subject to the case-insensitive database collation in the reference schema).
Deleting a book cascades to its reading records. Total pages must exceed zero.

## Clubs

POST/PUT:
```json
{"name":"Weekend Readers","description":"A club for book lovers."}
```
Response data:
```json
{"id":1,"name":"Weekend Readers","description":"A club for book lovers.","created_by":2,"creator_name":"Example User","member_count":1,"is_member":true,"created_at":"2026-12-21T12:00:00"}
```
A creator is automatically joined. No user_id in join/leave requests; JWT
identifies the current user. Join returns updated club data (201); leave returns
updated club data (200). Duplicate join returns 409. View members returns an
array of objects with id, user_id, name and joined_at. Deleting a club removes
its memberships by cascade. A creator may edit/delete even after leaving.

## Reading tracker

Create:
```json
{"book_id":1,"pages_read":50}
```
Update:
```json
{"pages_read":100}
```
Response data:
```json
{"id":1,"user_id":2,"user_name":"Example User","book_id":1,"title":"Atomic Habits","author":"James Clear","total_pages":320,"pages_read":100,"status":"reading","progress_percentage":31.25,"updated_at":"2026-12-21T12:00:00"}
```
The logged-in user owns newly created records. Ignore client-provided user_id
and status. Backend computes status: 0 = not_started, between 0 and total =
reading, total = completed. Progress percentage is rounded to two decimals.
Only one record per user/book is allowed. The book_id cannot be changed by PUT.
Administrators see all records by default; GET /reading-records?scope=mine shows
their own. Optional ?status=completed (or not_started / reading) filters lists.
For the personal dashboard, always use scope=mine, including for admins.

## Admin

GET /admin/users lists objects with id, name, email, role, created_at. DELETE
removes target user plus their related clubs, memberships and reading records.
Admins cannot delete their own account. The frontend must ask confirmation for
destructive actions; all permission enforcement also happens on the backend.

## Frontend integration example

```js
const API_BASE = "http://localhost:5000/api";

async function api(path, method = "GET", data = undefined) {
  const token = sessionStorage.getItem("token");
  const headers = { Accept: "application/json" };
  if (token) headers.Authorization = "Bearer " + token;
  if (data !== undefined) headers["Content-Type"] = "application/json";

  const response = await fetch(API_BASE + path, {
    method,
    headers,
    ...(data !== undefined ? { body: JSON.stringify(data) } : {})
  });
  const result = await response.json();
  if (response.status === 401 && !path.startsWith("/auth/")) {
    sessionStorage.removeItem("token");
    sessionStorage.removeItem("user");
    location.href = "index.html";
  }
  if (!response.ok || !result.success) {
    throw new Error(result.message || "Request failed.");
  }
  return result.data;
}

// Login
const session = await api("/auth/login", "POST", { email, password });
sessionStorage.setItem("token", session.token);
sessionStorage.setItem("user", JSON.stringify(session.user));

// List books
const books = await api("/books");

// Personal dashboard statistics from existing endpoints
const [records, clubs] = await Promise.all([
  api("/reading-records?scope=mine"),
  api("/clubs")
]);
const totalTracked = records.length;
const currentlyReading = records.filter(r => r.status === "reading").length;
const completed = records.filter(r => r.status === "completed").length;
const joinedClubs = clubs.filter(c => c.is_member).length;
```

Render user-provided strings as text, not unescaped HTML. Use server responses
to refresh affected views after writes. Never put administrator credentials or
the JWT secret into frontend source code.

## Database teammate checklist

Use the exact five tables and columns in the original shared specification.
The reference SQL illustrates all required FKs, cascades and unique pairs.
DATETIME fields must have suitable defaults; reading_records.updated_at should
update automatically. Cross-table page-count rules are enforced by the backend
during writes. Supply sample books and clubs, and create sample passwords with
bcrypt (not MySQL PASSWORD(), MD5, SHA-256, or plaintext).

GET /books with page or size returns data containing items, total, page and size. Page starts at 1. Size defaults to 10 and accepts 1 through 100. Without pagination the response remains an array. PUT /admin/users/:id returns the updated public user fields. Roles cannot be changed here.
