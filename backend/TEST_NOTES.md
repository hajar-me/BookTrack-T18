# Developer verification

22 pytest checks passed with the bundled SQLite test adapter. The same 22 checks passed with a separate temporary MariaDB 11.8.9 test fixture using the supplied schema and Flask/PyMySQL. One unrelated pytest plugin deprecation warning appeared. The bundled pytest command uses SQLite to avoid touching your data.

The database setup script was tested against an empty local MariaDB instance and rerun against populated tables. Reimporting the combined SQL kept the original counts of 4 users, 15 books, 3 clubs, 7 memberships and 6 reading records. Both seeded logins worked via Flask. The reader saw 3 personal reading records and the administrator saw all 6.

An earlier frontend test used jsdom with Flask and a temporary SQLite adapter. Testing on Windows, the batch launcher, XAMPP settings and live browser rendering remain local checks. This file records developer checks only.
