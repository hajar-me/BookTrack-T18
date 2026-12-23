"""Create a local administrator with a password chosen interactively."""
from getpass import getpass
import re
from app import create_app
from repository import add, find, commit
from models import User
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
        if find(User, email=email):
            print("This email is already in use; no existing account was changed.")
            return
        add(User(name=name, email=email, password_hash=hash_password(password), role="admin"))
        commit()
        print("Administrator created successfully.")


if __name__ == "__main__":
    main()
