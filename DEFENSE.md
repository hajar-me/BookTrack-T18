# Ten-minute live demo

Use a fresh demo account for reader actions. Do not remove real books or users.

- 0–2 minutes, frontend. Explain the problem of losing your place in a book. Register, sign in, open Books, change pages, find Atomic Habits and open Details.
- 2–5 minutes, backend (Hajar). Add the title and save 80 pages. Explain how the browser sends a PUT request to /api/reading-records/:id. Flask checks the token, the service checks ownership and limits, and the repository saves the change. Reload to show 25%. Show the clubs page and join a club.
- 5–8 minutes, database and tests. Explain the two link tables on slide 6. Log in as admin, create a temporary book, edit its total, then delete only that title. Show the unit and browser results.
- 8–10 minutes, documentation and close. Explain the three layers. Show the regression log and the limits of the local demonstration. Explain what each member actually contributed.

## Practice questions

**Why five tables?** Users, books and clubs are independent. Membership links users to clubs. A reading record links a user to a book and adds a page count.

**Why store pages instead of a percentage?** The service computes pages read divided by total pages times 100. A change to the total cannot leave a stale saved percentage.

**Can someone become an administrator at registration?** Registration assigns the reader role. The API checks the user's permissions even if someone opens an admin page directly.

**How do 401 and 403 differ?** A 401 indicates missing or invalid authentication. A 403 means the authenticated account lacks permission.

**What happens if two people read the same title?** The unique key uses both user ID and book ID. Each reader has their own record.

**What remains before public deployment?** Replace demo credentials, use HTTPS and a production server, and move revoked token IDs to persistent storage. The current logout list resets on restart.

**What did testing prove?** The automated run covered specific workflows with disposable data. It does not establish production reliability or performance under load.
