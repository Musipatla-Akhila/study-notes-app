import os

from dotenv import load_dotenv

ENV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
load_dotenv(ENV_FILE, encoding="utf-8-sig")  # also works if the file has a BOM

if not os.environ.get("SECRET_KEY"):
    raise SystemExit(f"SECRET_KEY is missing. Add it to this file: {ENV_FILE}")


class Config:
    SECRET_KEY = os.environ["SECRET_KEY"]
    DATABASE_URL = os.environ.get("DATABASE_URL", "dbname=study_notes_db user=postgres")
    SESSION_COOKIE_SAMESITE = "Lax"
