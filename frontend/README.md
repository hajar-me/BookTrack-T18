# BookTrack frontend

Adapted from the team's Chapter & Co. prototype, using HTML, CSS, Bootstrap 5
and vanilla JavaScript. The eight pages now use Flask REST endpoints rather than
browser-only demo tables. Start the server on port 5500 from this folder:

    python -m http.server 5500

Open http://127.0.0.1:5500/index.html with Flask running on port 5000 and the
team's MySQL database initialized. See ../START_HERE.md for full setup.

The token and current user metadata are kept in sessionStorage; all real
data and authentication are managed by the backend. No fixed credentials
or demo datasets are included in this frontend. Login/register use jwt
authentication from the Flask backend and admin links are role-filtered.
See ../backend/API_GUIDE.md for all paths and request/response field names.

Bootstrap 5.3.3 is vendored in vendor/ (MIT license included); Google Fonts
from the original design are optional. No React, Node build, Spring Boot,
or server-side templating is used.
