# Backend

The backend is a Flask REST API. It receives requests from the frontend and reads or updates records in MySQL.

## Files

| File or folder | Purpose |
| --- | --- |
| app.py | Creates the Flask app and registers API routes |
| config.py | Loads settings from the environment |
| db.py | Configures the database engine and request sessions |
| routes/ | HTTP endpoints for authentication, books, clubs, tracker and admin |
| services/ | Business rules and operations |
| repository.py | Database queries and persistence |
| models.py | SQLAlchemy models for the five database tables |
| utils/ | Validation, authentication, authorization and API response helpers |
| setup_local.py | Sets up local environment variables |
| prepare_demo.py | Initializes the database if needed |
| create_admin.py | Creates a local administrator account |
| tests/ | Automated test cases |

## Example request

The reading tracker sends a PUT request to /api/reading-records/:id with the number of pages read.

The route calls the reading service. The service validates the record, checks permissions and calculates the percentage. It saves the update through the repository. The frontend receives a JSON response and displays the new progress.

See API_GUIDE.md for request and response examples.

## Testing

From the backend folder, use:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Tests use isolated data. TEST_NOTES.md records the completed developer checks. The group can record its own test results using docs/MANUAL_TEST_PLAN.md.

## Notes and limitations

- Authentication uses JWTs and passwords are stored as bcrypt hashes.
- Logout revocation is stored in memory and resets on restart.
- The development server is for local use only.
- An administrator cannot delete their own account.
- A club's creator automatically joins the club. Leaving does not transfer ownership.
- Book page-count edits cannot invalidate existing reading records.
- Admins can update or delete any reading record. Creating a record adds it to the current account.
- The dashboard uses the existing list endpoints. Add scope=mine for an administrator's personal records.
- Only the health checks, login and registration are public.
