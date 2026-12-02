"""Create local-only installation secrets without overwriting existing values."""
import json
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
USERS = ("campus_admin", "mali_student", "arun_lecturer")


def initialize(root=ROOT):
    local = root / ".local"
    local.mkdir(exist_ok=True)
    env = root / ".env"
    if not env.exists():
        with env.open("x", encoding="utf-8") as stream:
            stream.write(f"SECRET_KEY={secrets.token_urlsafe(56)}\nDEBUG=False\n")
    credentials = local / "demo-logins.json"
    if not credentials.exists():
        with credentials.open("x", encoding="utf-8") as stream:
            json.dump({name: secrets.token_urlsafe(16) for name in USERS}, stream, indent=2)


if __name__ == "__main__":
    initialize()
