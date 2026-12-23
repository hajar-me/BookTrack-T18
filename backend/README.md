# BookTrack backend

See ../START_HERE.md for Windows setup, database import and sample accounts. Run python -m pytest -q in this folder for isolated tests.

## 6. Files

- app.py — application factory, API registration, JSON error handlers.
- config.py and db.py configure the database and request sessions.
- services/ contains business rules. repository.py and models.py handle database access with SQLAlchemy and PyMySQL.
- routes/ — five modules for authentication, books, clubs, reading, admins.
- utils/ — JWT, password hashing, authorization, validation and JSON responses.
- setup_local.py — generates private local environment settings.
- create_admin.py — optional secure local admin setup.
- tests/ — developer tests, separate from the final team test report.
- ../database/schema.sql — shared MySQL/MariaDB schema.

## 7. Commit and collaboration

Commit source, .env.example, requirements.txt, and API docs to the team's
repository. Never commit .env, .venv, cache folders, real credentials or JWTs.
Keep the root project's .gitignore too. Use actual meaningful commits for the
work you perform; don't fabricate Git history.

## 8. Local demo limitations and decisions

- JWT revocation uses an in-memory blocklist. It resets on restart and is not
  shared across processes; a production app would use persistent revocation.
- The development server binds only to 127.0.0.1 and disables debug mode.
- An administrator cannot delete their own account.
- A club creator automatically joins the club. Leaving does not transfer ownership.
- Book page-count changes that invalidate reading progress are rejected; valid
  changes recalculate status for affected records.
- Dashboard stats are derived from existing list endpoints, not extra endpoints.
- Admins can update/delete any reading record; creating a record adds it to the
  logged-in admin's own tracker. Admin listing defaults to all records;
  use ?scope=mine for their personal dashboard and reading tracker.
- All business endpoints require bearer authentication. Health and registration/
  login endpoints are public.
- Backend features and contracts follow the shared prompt. The selected Flask
  and plain-JavaScript stack still depends on teacher approval if required.
