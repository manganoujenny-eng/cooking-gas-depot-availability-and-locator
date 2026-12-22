from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field

Role = Literal['admin', 'manager', 'customer']

class StrictModel(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)

class Credentials(StrictModel):
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)

class Registration(Credentials):
    # No "role" field on purpose: nobody can make themselves an admin.
    fullName: str = Field(min_length=2, max_length=100)

class RoleChange(StrictModel):
    role: Role
