from fastapi import APIRouter, FastAPI, Depends
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.engine import Connection
from .settings import get_settings
from .db import get_connection
from .errors import ApiProblem, problem_handler, validation_handler
from .routers import auth, users

app = FastAPI(title='Cooking Gas Depot Availability and Locator API', version='1.0.0',
              description='IUC BTECH CSE 3, Group 03. Find nearby depots offering the required gas brand or cylinder size.')
app.add_middleware(CORSMiddleware, allow_origins=[v.strip() for v in get_settings().cors_origins.split(',') if v.strip()],
                   allow_credentials=False, allow_methods=['GET', 'POST', 'PUT', 'PATCH', 'DELETE'],
                   allow_headers=['Authorization', 'Content-Type'])
app.add_exception_handler(ApiProblem, problem_handler)
app.add_exception_handler(RequestValidationError, validation_handler)

# Every route added to this router starts with /api/v1.
# A router file therefore only declares its own part, e.g. APIRouter(prefix='/depots').
api_v1 = APIRouter(prefix='/api/v1')
api_v1.include_router(auth.router)
api_v1.include_router(users.router)

@api_v1.get('/health', tags=['Operations'])
def health(conn: Connection = Depends(get_connection)):
    conn.execute(text('SELECT 1'))
    return {'data': {'status': 'ok'}}

app.include_router(api_v1)
