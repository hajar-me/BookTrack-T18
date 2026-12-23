# Verification on 23 December 2026

From backend run python -m pytest -q. All 25 cases passed in isolated SQLite, including seven unit cases. Chromium passed 23 browser checks using temporary MariaDB 11.8.9 and the initial seed rows. Running prepare_demo twice preserved the table counts of 4 users, 15 books, 3 clubs, 7 memberships and 6 reading records.

See docs/D3_Test_Report_BookTrack.pdf and docs/evidence. For a repeat browser run use a disposable seeded database only. Start the website and API on ports 5500 and 5000. With Node and Playwright installed, run npx playwright install chromium then node qa/browser.cjs from the root. This changes demo data and replaces screenshots. Manual team checks and the Windows launcher require a separate run on the classroom laptop.
