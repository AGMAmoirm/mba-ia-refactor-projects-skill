import os
import secrets

SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///tasks.db")
SQLALCHEMY_TRACK_MODIFICATIONS = False
PORT = int(os.getenv("PORT", "5000"))
