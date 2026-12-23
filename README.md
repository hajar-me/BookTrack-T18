# BookTrack

**Software Project Training | Topic T-18 — Book Club & Reading Tracker**

BookTrack is a web application that allows readers to discover books, track their reading progress and participate in book clubs. Administrators can manage books, user accounts and reading records.

## Team Members — Group 23

| Member | Student ID | GitHub | Responsibility |
| --- | --- | --- | --- |
| Princess A Vincent | 202353080034 | PrincessAVincent | Frontend development: accounts, dashboard, catalogue and interface design |
| Hallyyeva Aknur | 202353080199 | hallyyeva2606-afk | Frontend development: reading tracker, book clubs, administration and JavaScript |
| Ennaji Hajar | 202353080156 | hajar-me | Backend and database development: authentication, security, users and books |
| Githuki Mark Gachoka | 202353080171 | Rannnisfootstool | Backend and database development: clubs, membership and reading progress |

Detailed responsibilities and contributions are available in [TEAM_REVIEW.md](docs/TEAM_REVIEW.md).

## Technologies

| Layer | Technology |
| --- | --- |
| Presentation layer | HTML, CSS, Bootstrap and JavaScript |
| Business logic layer | Python and Flask |
| Data access layer | SQLAlchemy, PyMySQL and MySQL/MariaDB |

The frontend communicates with the Flask REST API through HTTP requests. The backend processes business rules and interacts with the database to retrieve and store information.

## Main Features

- User registration, login and logout.
- User authentication and role-based authorization.
- Book catalogue with search, filtering and pagination.
- Individual book details.
- Personal reading progress and reading-status tracking.
- Book club creation and membership management.
- Administrator management of books and user accounts.

## Database

The database contains five related tables:

- `users`
- `books`
- `clubs`
- `club_members`
- `reading_records`

Primary keys, foreign keys and database constraints are used to maintain data integrity.

## Running the Project

### Requirements

- Python 3
- XAMPP with MySQL/MariaDB
- Internet connection for the initial dependency installation

### Instructions

1. Start MySQL in the XAMPP Control Panel.
2. Open the BookTrack project folder.
3. Run `Start_BookTrack.bat`.
4. Keep both server windows running.
5. Open the following address in your browser:

http://127.0.0.1:5500/index.html

The backend runs on port 5000 and the frontend runs on port 5500.

For manual installation and configuration, see [START_HERE.md](START_HERE.md).

## Demo Accounts

| Role | Email | Password |
| --- | --- | --- |
| Administrator | admin@example.test | AdminDemo42! |
| Reader | reader@example.test | ReaderDemo42! |

These accounts are intended for a fresh local demonstration database. If an existing BookTrack database is detected, its records are preserved.

Do not reuse the demonstration passwords or publish private environment settings.

## Project Structure

| Folder | Description |
| --- | --- |
| frontend/ | HTML pages, CSS stylesheets, JavaScript and Bootstrap |
| backend/ | Flask application, API routes, services, models and tests |
| database/ | Database schema, seed data and installation SQL |
| docs/ | Project reports, presentation and testing evidence |
| qa/ | Browser testing script |

## API Documentation

The application provides 24 business API endpoints covering authentication, books, users, clubs, membership and reading records.

For endpoint details and examples, see the [API Guide](backend/API_GUIDE.md).

## Project Deliverables

| Deliverable | Document |
| --- | --- |
| D1 — Requirements | [Software Requirements Specification](docs/D1_SRS_BookTrack.pdf) |
| D2 — Design and Development | [System Design and Development Report](docs/D2_Design_Development_BookTrack.pdf) |
| D3 — Testing | [Test Report](docs/D3_Test_Report_BookTrack.pdf) |
| D4 — Presentation | [Project Presentation](docs/D4_BookTrack.pptx) |
| D5 — Source Code | Available in this repository |

Editable report documents are included in the docs folder.

## Testing

From the backend folder, run:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

The automated verification performed on 23 December 2026 recorded:

- 25 passing pytest cases.
- 23 passing browser checks.

Test details and evidence are available in [TEST_NOTES.md](backend/TEST_NOTES.md). Individual team members should record their own final verification results.

## GitHub Repository

- Repository: BookTrack-T18
- Owner: hajar-me
- Main branch: main
- Visibility: Private

https://github.com/hajar-me/BookTrack-T18

All four group members have access to the repository.

## Acknowledgments and Limitations

The frontend is based on the group's Chapter & Co. prototype. AI assistance was used during implementation, integration, testing and documentation. Individual team contributions are documented in the team review file.

Bootstrap 5.3.3 is included under the MIT license. The frontend also uses optional Google Fonts.

BookTrack is intended for a local classroom demonstration. See [backend notes](backend/README.md) for known limitations.