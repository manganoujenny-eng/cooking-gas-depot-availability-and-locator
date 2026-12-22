from fastapi.testclient import TestClient
from app.create_admin import make_admin
from app.main import app

client = TestClient(app)
PASSWORD = 'long-test-password'

def register(email):
    res = client.post('/api/v1/auth/register', json={'fullName': 'Test User', 'email': email, 'password': PASSWORD})
    assert res.status_code == 201, res.text
    data = res.json()['data']
    return data['user'], {'Authorization': f"Bearer {data['accessToken']}"}

def test_register_login_and_me():
    user, headers = register('Login@example.com')
    assert user['role'] == 'customer'
    signed_in = client.post('/api/v1/auth/login', json={'email': 'LOGIN@example.com', 'password': PASSWORD})
    assert signed_in.status_code == 200
    assert signed_in.json()['data']['user'] == user
    assert client.get('/api/v1/auth/me', headers=headers).json()['data'] == user

def test_wrong_password_and_duplicate_email():
    register('twice@example.com')
    body = {'fullName': 'Test User', 'email': 'twice@example.com', 'password': PASSWORD}
    assert client.post('/api/v1/auth/register', json=body).status_code == 409
    wrong = client.post('/api/v1/auth/login', json={'email': 'twice@example.com', 'password': 'not-the-password'})
    assert wrong.status_code == 401

def test_only_an_admin_can_change_roles():
    admin, admin_headers = register('admin@example.com')
    target, target_headers = register('target@example.com')
    url = f"/api/v1/users/{target['id']}/role"

    assert client.patch(url, json={'role': 'manager'}).status_code == 401
    assert client.patch(url, json={'role': 'admin'}, headers=target_headers).status_code == 403

    assert make_admin('admin@example.com') is True
    changed = client.patch(url, json={'role': 'manager'}, headers=admin_headers)
    assert changed.status_code == 200
    # The old token sees the new role immediately, without a new login.
    assert client.get('/api/v1/auth/me', headers=target_headers).json()['data']['role'] == 'manager'

    assert client.patch(url, json={'role': 'boss'}, headers=admin_headers).status_code == 422
    assert client.patch('/api/v1/users/99999/role', json={'role': 'manager'}, headers=admin_headers).status_code == 404
    own = client.patch(f"/api/v1/users/{admin['id']}/role", json={'role': 'customer'}, headers=admin_headers)
    assert own.status_code == 409

def test_make_admin_needs_an_existing_account():
    assert make_admin('nobody@example.com') is False
