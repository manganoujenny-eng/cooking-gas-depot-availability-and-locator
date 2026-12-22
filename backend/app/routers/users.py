from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.engine import Connection
from ..db import get_connection
from ..errors import ApiProblem
from ..schemas import RoleChange
from ..security import require_admin

router = APIRouter(prefix='/users', tags=['Users (admin)'])

@router.patch('/{user_id}/role')
def change_role(user_id: int, body: RoleChange, admin: dict = Depends(require_admin),
                conn: Connection = Depends(get_connection)):
    if user_id == admin['id']:
        # Prevents the last admin from locking everybody out by mistake.
        raise ApiProblem(409, 'OWN_ROLE', 'You cannot change your own role')
    with conn.begin():
        user = conn.execute(text("""
            UPDATE app_users SET role = :role WHERE id = :uid
            RETURNING id, full_name, email, role
        """), {'role': body.role, 'uid': user_id}).mappings().first()
    if user is None:
        raise ApiProblem(404, 'NOT_FOUND', 'User not found')
    return {'data': dict(user)}
