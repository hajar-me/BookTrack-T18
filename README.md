# BookTrack

**Software Project Training | Topic T-18 — Book Club & Reading Tracker**

BookTrack is a web application for readers who want to keep track of their books and reading progress. Readers can browse the catalogue, join book clubs and manage their personal reading records. An administrator can manage books, accounts and records.

## Team

Group 23 has four members. The agreed work split is:

| Member | Student ID | GitHub | Area |
| --- | --- | --- | --- |
| Princess A Vincent | 202353080034 | PrincessAVincent | Frontend: accounts, dashboard, catalogue, shared design |
| Hallyyeva Aknur | 202353080199 | hallyyeva2606-afk | Frontend: tracker, clubs, admin, JavaScript |
| Ennaji Hajar | 202353080156 | hajar-me | Backend and database: accounts, books, security |
| Githuki Mark Gachoka | 202353080171 | Rannnisfootstool | Backend and database: clubs, membership, tracking |

See [team responsibilities and actual contribution log](docs/TEAM_REVIEW.md).

## Technologies

| Layer | Technology |
| --- | --- |
| Frontend | HTML, CSS, Bootstrap, JavaScript |
| Backend | Python, Flask, SQLAlchemy, PyMySQL |
| Database | MySQL (also tested with MariaDB) |

The browser sends HTTP requests to the Flask API. API routes call service functions, which apply the business rules. SQLAlchemy and PyMySQL handle access to the database.

## Main features

- Register, log in and log out.
- Browse, search and filter the book catalogue.
- Open a book's details and record reading progress.
- Create a book club, join or leave a club and view members.
- Manage books and accounts with administrator permissions.

## Run locally

Requirements: Python 3, XAMPP with MySQL/MariaDB and an internet connection for the first installation.

1. Start MySQL in XAMPP.
2. Run `Start_BookTrack.bat` from the project folder.
3. Keep the two server windows open.
4. Open http://127.0.0.1:5500/index.html.

Flask runs on port 5000 and the frontend runs on port 5500. For manual setup, see [START_HERE.md](START_HERE.md).

### Sample accounts

| Role | Email | Password |
| --- | --- | --- |
| Administrator | admin@example.test | AdminDemo42! |
| Reader | reader@example.test | ReaderDemo42! |

These accounts are for a fresh local demo database. If BookTrack already exists in MySQL, the launcher keeps its data. Use the existing accounts in that case. Do not reuse the sample passwords or publish private environment settings.

## Folder structure

| Folder | Contents |
| --- | --- |
| frontend/ | HTML pages, styles, JavaScript and Bootstrap |
| backend/ | Flask application, API routes, services, models and tests |
| database/ | Schema, seed data and combined installation SQL |
| docs/ | Requirements, design and testing reports, slides and test evidence |
| qa/ | Browser test script |

The database has five related tables: users, books, clubs, club_members and reading_records. The API has 24 business endpoints. See [API guide](backend/API_GUIDE.md) for the routes and examples.

## Reports and presentation

- [D1 — Requirements](docs/D1_SRS_BookTrack.pdf)
- [D2 — Design and development](docs/D2_Design_Development_BookTrack.pdf)
- [D3 — Testing](docs/D3_Test_Report_BookTrack.pdf)
- [D4 — PowerPoint](docs/D4_BookTrack.pptx)

Editable report originals are in the same folder.

## Testing

From the backend folder, using its virtual environment:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

The automated verification on 23 December 2026 passed 25 pytest cases and 23 browser checks. Details and evidence are in [the test notes](backend/TEST_NOTES.md) and docs. Each team member should also run the project and record their own checks.

## References and assistance

The frontend is based on the group's Chapter & Co. prototype. ChatGPT assisted with implementation, integration, refactoring, tests and documentation. The repository history records both the imported project and assisted revisions. Individual contributions should be recorded as the team completes and reviews its work.

Bootstrap 5.3.3 is included under the MIT license (frontend/vendor/BOOTSTRAP-LICENSE.txt). The frontend also uses optional Google Fonts.

This application is intended for a local classroom demonstration. See [backend notes](backend/README.md) for the limitations.
