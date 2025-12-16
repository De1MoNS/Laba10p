import pytest
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    return app.test_client()

def test_add_user_missing_email(client):
    resp = client.post('/api/users/', json={
        'surname': 'Test',
        'name': 'User',
        'age': 20,
        'position': 'engineer',
        'speciality': 'IT',
        'address': 'module_1'
    })
    assert resp.status_code == 400
    assert 'email' in resp.json['error']

def test_get_user_not_found(client):
    resp = client.get('/api/users/999')
    assert resp.status_code == 404