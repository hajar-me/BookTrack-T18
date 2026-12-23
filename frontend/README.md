# Frontend

The interface is based on the group's Chapter & Co. prototype. It uses HTML, CSS, Bootstrap 5 and JavaScript. The pages communicate with the Flask API using Fetch.

## Run the frontend

Run the following command from this folder:

```powershell
python -m http.server 5500 --bind 127.0.0.1
```

Open http://127.0.0.1:5500/index.html. The Flask API must also be running on port 5000 with MySQL available. See ../START_HERE.md for the full setup.

## Authentication and data

After login, the current user and JWT are stored in sessionStorage. Protected requests send the token to the API. The interface displays administrator actions based on the current role, and the backend checks permissions for every protected operation.

The JavaScript loads books, clubs, users and reading records from the API. The endpoint list is in ../backend/API_GUIDE.md.

Bootstrap 5.3.3 is included in vendor/ with its MIT license.
