# BookTrack | T-18
## Windows quick start
1. Extract the entire archive to a new folder. Leave earlier versions untouched.
2. Start MySQL in XAMPP. Stop older BookTrack servers on ports 5000 and 5500.
3. Double-click Start_BookTrack.bat. Allow time for the first Python dependency installation. Keep both server windows open. The site opens at http://127.0.0.1:5500/index.html.
4. Sign in with one of the local classroom accounts below. Close both server windows to stop.

| Role | Email | Password |
|---|---|---|
| Administrator | admin@example.test | AdminDemo42! |
| Reader | reader@example.test | ReaderDemo42! |
| Other readers | omar@example.test or lina@example.test | ReaderDemo42! |

Only use the sample accounts for a local demo. Never reuse their passwords. The SQL stores bcrypt hashes. Keep .env private. Logout revocation resets when Flask restarts.

## Setup details
The launcher uses Python on PATH and needs internet for initial package installation. It creates backend/.venv and a private backend/.env with a random JWT secret. Defaults are local XAMPP root, empty password, port 3306. If different, edit backend/.env and run again. A new copy in a new folder still shares the local booktrack database.

Automatic setup imports database/booktrack.sql only when the local booktrack database has no tables. It skips existing tables and checks table counts. If you already have a compatible empty schema, start Apache, open http://localhost/phpmyadmin/ and import database/seed.sql. The seed loads only if all five tables are empty. If you already have populated tables, use your existing accounts and data. Back up existing work before any schema changes.

## Manual alternative
In phpMyAdmin import database/booktrack.sql once, or import schema.sql followed by seed.sql. Check the five tables. From the extracted root open a PowerShell terminal and run each line.

    Set-Location backend
    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe setup_local.py
    .\.venv\Scripts\python.exe app.py

In a second terminal at the extracted root run

    python -m http.server 5500 --bind 127.0.0.1 --directory frontend

Check http://127.0.0.1:5000/api/health/db and then open http://127.0.0.1:5500/index.html.
For an existing database without an administrator, use the backend virtual environment to run create_admin.py.

## Team checks
Sign in as the sample reader. The Hobbit should show 155 of 310 pages. Update it, refresh, and confirm the change. Join Beyond Earth and check the dashboard. Log out and sign in as the administrator to confirm the reader's progress is visible. Add a book and search for it as a reader. Record your own results for the course.

See backend/API_GUIDE.md for the 23 routes and backend/TEST_NOTES.md for developer checks.
