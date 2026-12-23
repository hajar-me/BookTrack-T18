"""Create a private local .env without overwriting existing credentials."""
from pathlib import Path
import secrets

folder = Path(__file__).resolve().parent
env = folder / ".env"

if env.exists() and env.read_text(encoding="utf-8").strip():
    print(".env already contains settings; leaving it unchanged.")
    print("Check DB credentials and JWT_SECRET_KEY before starting Flask.")
else:
    template = (folder / ".env.example").read_text(encoding="utf-8")
    env.write_text(
        template.replace("REPLACE_WITH_RANDOM_SECRET", secrets.token_hex(32)),
        encoding="utf-8",
    )
    print(".env created with a random JWT secret.")
    print("Edit database credentials if your local XAMPP settings differ.")
