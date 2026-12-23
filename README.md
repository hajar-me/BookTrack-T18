# BookTrack — T-18 Book Club & Reading Tracker

A classroom full-stack application for browsing books, tracking reading progress, and managing book clubs. Administrators manage the catalogue, accounts, clubs, and reading records.

## Prerequisites and quick start

- Windows, Python 3, XAMPP with MySQL/MariaDB, and an internet connection for the first dependency installation.
- Start MySQL in XAMPP; make sure ports 5000 and 5500 are free.
- Double-click `Start_BookTrack.bat`. Keep both server windows open.
- Open http://127.0.0.1:5500/index.html.
- For manual setup, database import, and troubleshooting, see [START_HERE.md](START_HERE.md).

For a fresh, seeded **local demonstration only**:

| Role | Email | Demo password |
| --- | --- | --- |
| Administrator | admin@example.test | AdminDemo42! |
| Reader | reader@example.test | ReaderDemo42! |

Never use these sample passwords on a public deployment. Existing installations may have different local accounts. Never commit your actual `.env`, JWTs, personal database exports, or real credentials.

## Architecture and features

- **Frontend:** nine HTML pages, CSS, Bootstrap 5, vanilla JavaScript and Fetch API.
- **Backend:** Python Flask REST API (24 business routes), SQLAlchemy, PyMySQL, JWT, bcrypt, input validation and role checks.
- **Database:** MySQL/MariaDB, five related tables with foreign keys.
- **Modules:** book catalogue (CRUD, search and filter), reading tracker (CRUD and calculated progress), book clubs (CRUD and membership).
- **Authentication:** registration, login and logout, user and administrator roles.

## Project files

- `frontend/`: browser interface.
- `backend/`: Flask application, routes, tests, and setup.
- `database/schema.sql`: database schema.
- `database/seed.sql`: classroom demo data.
- `database/booktrack.sql`: combined schema and seed initialization.
- [API guide](backend/API_GUIDE.md) and Postman collection in `backend/`.
- [Developer test notes](backend/TEST_NOTES.md).

## Testing

From the backend directory, with the virtual environment prepared:

    python -m pytest -q

The automated test fixture uses isolated data and does not modify the live classroom database. Record your team's actual manual test results separately.

## Credits and limitations

The interface is adapted from the team's Chapter & Co. prototype, with AI-assisted implementation and integration. Bootstrap 5.3.3 is supplied under the MIT license (see `frontend/vendor/BOOTSTRAP-LICENSE.txt`). Optional fonts are Google Fonts. See [backend README](backend/README.md) for known local-demo limitations, including in-memory JWT revocation.

This repository starts from the already integrated project; the imported baseline is not a reconstruction of past development history.

## Course materials

See docs for D1 requirements, D2 design and development, D3 test results and D4 slides. The manual plan is a blank worksheet for the team's separate rehearsal. DEFENSE.md gives a ten-minute walkthrough. See SUBMISSION.md for packaging and publishing. The project includes AI-assisted refactoring, tests and documentation. Everyone should review and explain the code they submit.
