from datetime import datetime, timedelta, timezone
import jwt
from jwt import InvalidTokenError
from argon2 import PasswordHasher, exceptions as argon_errors
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import text
from sqlalchemy.engine import Connection
from .db import get_connection
from .errors import ApiProblem
from .settings import get_settings

hasher = PasswordHasher()
bearer = HTTPBearer(auto_error=False)

def hash_password(password: str) -> str:
    return hasher.hash(password)

def verify_password(password: str, stored_hash: str) -> bool:
    try:
        return hasher.verify(stored_hash, password)
    except (argon_errors.VerificationError, argon_errors.InvalidHashError):
        return False

def make_token(user_id: int) -> str:
    expiration = datetime.now(timezone.utc) + timedelta(hours=1)
    return jwt.encode({'sub': str(user_id), 'exp': expiration}, get_settings().jwt_secret, algorithm='HS256')

def current_user_id(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> int:
    if credentials is None or credentials.scheme.lower() != 'bearer':
        raise ApiProblem(401, 'UNAUTHENTICATED', 'Authentication required')
    try:
        payload = jwt.decode(credentials.credentials, get_settings().jwt_secret,
                             algorithms=['HS256'], options={'require': ['exp', 'sub']})
        user_id = int(payload['sub'])
        if user_id <= 0:
            raise ValueError('Invalid user ID')
        return user_id
    except (InvalidTokenError, ValueError, TypeError, KeyError):
        raise ApiProblem(401, 'UNAUTHENTICATED', 'Invalid or expired access token')

def current_user(user_id: int = Depends(current_user_id),
                 conn: Connection = Depends(get_connection)) -> dict:
    """Return the logged-in user. The role is read from the database, so a role change applies at once."""
    # conn.begin() closes this transaction, so the route can open its own one afterwards.
    with conn.begin():
        user = conn.execute(text("""
            SELECT id, full_name, email, role FROM app_users WHERE id = :uid
        """), {'uid': user_id}).mappings().first()
    if user is None:
        raise ApiProblem(401, 'ACCOUNT_NOT_FOUND', 'User no longer exists')
    return dict(user)

def require_role(*allowed: str):
    """Build a dependency that accepts only the given roles and answers 403 to the others."""
    def check(user: dict = Depends(current_user)) -> dict:
        if user['role'] not in allowed:
            raise ApiProblem(403, 'FORBIDDEN', 'Your role does not allow this action')
        return user
    return check

require_admin = require_role('admin')
