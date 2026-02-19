import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:password@localhost:5432/user_db"
)

SQLALCHEMY_ECHO = os.getenv("SQLALCHEMY_ECHO", False)
