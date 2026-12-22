import os
# Set mandatory config before importing the application; no connection is opened on import.
# Assigned directly, so tests can never touch your real database.
os.environ['DATABASE_URL'] = 'sqlite+pysqlite:///:memory:'
os.environ['JWT_SECRET'] = 'test-only-32-plus-characters-not-for-use-in-production'

from app.db import engine
from sqlalchemy import text

# SQLite is a lightweight substitute used only to exercise endpoint logic.
# Keep these columns in step with db/001_users_depots.sql.
with engine.begin() as conn:
    conn.execute(text("""CREATE TABLE IF NOT EXISTS app_users (
        id INTEGER PRIMARY KEY AUTOINCREMENT, full_name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'customer' CHECK (role IN ('admin', 'manager', 'customer')),
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"""))
