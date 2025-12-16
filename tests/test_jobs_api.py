import pytest
from app import app

@pytest.fixture
def client():
    app.config['TESTING'] = True
    return app.test_client()

def test_get_all_jobs(client):
    resp = client.get('/api/jobs/')
    assert resp.status_code == 200
    assert isinstance(resp.json, list)

def test_add_job_duplicate_id(client):
    client.post('/api/jobs/', json={
        'id': 1,
        'team_leader': 1,
        'job': 'test',
        'work_size': 5
    })
    resp = client.post('/api/jobs/', json={
        'id': 1,
        'team_leader': 1,
        'job': 'dup',
        'work_size': 5
    })
    assert resp.status_code == 400
    assert resp.json['error'] == 'Id already exists'

def test_delete_job(client):
    client.post('/api/jobs/', json={
        'id': 999,
        'team_leader': 1,
        'job': 'to delete',
        'work_size': 1
    })
    resp = client.delete('/api/jobs/999')
    assert resp.status_code == 200
    resp = client.get('/api/jobs/999')
    assert resp.status_code == 404