import pytest
from pydantic import ValidationError
from fastapi.testclient import TestClient
from app.schemas import Registration
from app.main import app

client = TestClient(app)

def test_nobody_can_choose_their_role_when_registering():
    with pytest.raises(ValidationError):
        Registration(fullName='Ada', email='ada@example.com', password='long-enough-password', role='admin')

def test_all_routes_use_the_v1_prefix():
    paths = client.get('/openapi.json').json()['paths']
    assert paths
    assert all(path.startswith('/api/v1/') for path in paths)

def test_invalid_input_has_consistent_error_envelope():
    response = client.post('/api/v1/auth/login', json={'email': 'not-an-email', 'password': 'x'})
    assert response.status_code == 422
    assert response.json()['error']['code'] == 'INVALID_INPUT'

def test_no_token_is_rejected():
    response = client.get('/api/v1/auth/me')
    assert response.status_code == 401
    assert response.json()['error']['code'] == 'UNAUTHENTICATED'

def test_browser_may_send_patch():
    response = client.options('/api/v1/users/1/role', headers={
        'Origin': 'http://localhost:5173', 'Access-Control-Request-Method': 'PATCH'})
    assert response.status_code == 200
