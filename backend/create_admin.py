"""Create a local administrator with a password chosen interactively."""
from getpass import getpass
import re
from app import create_app
from db import query_one, execute, commit
from utils.security import hash_password


def main():
    name = input("Admin display name: ").strip()
    email = input("Admin email: ").strip().lower()
    password = getpass("Admin password (at least 8 characters): ")
    if password != getpass("Confirm password: "):
        print("Passwords do not match.")
        return
    if not name or len(name) > 100 or len(email) > 100 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        print("Invalid name or email.")
        return
    if len(password) < 8 or len(password.encode("utf-8")) > 72:
        print("Password must have at least 8 characters and at most 72 UTF-8 bytes.")
        return
    with create_app().app_context():
        if query_one("SELECT id FROM users WHERE email=%s", (email,)):
            print("This email is already in use; no existing account was changed.")
            return
        execute(
            "INSERT INTO users (name, email, password_hash, role) VALUES (%s,%s,%s,'admin')",
            (name, email, hash_password(password)),
        )
        commit()
        print("Administrator created successfully.")


if __name__ == "__main__":
    main()
