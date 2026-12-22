"""Give the admin role to an account that is already registered.

The first admin cannot be created through the API, so run this once from the backend folder:
    python -m app.create_admin admin@example.com
"""
import sys
from sqlalchemy import text
from .db import engine

def make_admin(email: str) -> bool:
    with engine.begin() as conn:
        result = conn.execute(text("UPDATE app_users SET role = 'admin' WHERE email = :email"),
                              {'email': email.strip().lower()})
    return result.rowcount == 1

if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('Usage: python -m app.create_admin <email>')
    if not make_admin(sys.argv[1]):
        sys.exit('No account has this email. Register it first.')
    print(f'{sys.argv[1]} is now an admin.')
