import pytest
import json
from app.models.bug import Bug
from app.models.user import User
from app.extensions import db


@pytest.fixture
def auth_tokens(client, app):
    """Creates a user and returns their access token."""
    with app.app_context():
        # Create user
        user = User(username='test_user', email='test@example.com')
        user.set_password('securepass')
        db.session.add(user)
        db.session.commit()

        user_id = user.id

    resp = client.post('/api/v1/auth/login', json={'username': 'test_user', 'password': 'securepass'})
    assert resp.status_code == 200

    token = resp.get_json()['data']['token']

    return {'headers': {'Authorization': f'Bearer {token}'}, 'user_id': user_id}


@pytest.fixture
def test_bug(app, auth_tokens):
    """Creates a Bug object owned by the test user."""
    with app.app_context():
        bug = Bug(
            title="Initial Test Bug",
            description="This is a bug description.",
            user_id=auth_tokens['user_id'],
            status='open'
        )
        db.session.add(bug)
        db.session.commit()
        bug_id = bug.id

        return {'id': bug_id, 'title': bug.title, 'description': bug.description}


@pytest.fixture
def other_user_bug(app):
    """Creates a second user and their bug."""
    with app.app_context():
        # Create a second user
        other_user = User(username='other_user', email='other@example.com')
        other_user.set_password('otherpass')
        db.session.add(other_user)
        db.session.commit()
        
        # Create a bug for the second user
        other_bug = Bug(
            title="Other User's Bug",
            description="Should not be visible to test_user.",
            user_id=other_user.id,
            status='open'
        )
        db.session.add(other_bug)
        db.session.commit()

        other_bug_id = other_bug.id
        return {'id': other_bug_id, 'title': other_bug.title}


def test_create_bug(client, auth_tokens, app):
    """Tests bug creation with valid data."""
    payload = {
        'title': 'New Bug Report',
        'description': 'Something is broken.',
        'status': 'open'
    }
    
    resp = client.post('/api/v1/bugs', json=payload, headers=auth_tokens['headers'])
    assert resp.status_code == 201
    
    data = resp.get_json()['data']
    assert data['title'] == 'New Bug Report'
    assert data['user_id'] == auth_tokens['user_id']

    # Test database persistence
    with app.app_context():
        bug = Bug.query.filter_by(id=data['id']).first()
        assert bug is not None
        assert bug.title == 'New Bug Report'


def test_create_bug_validation_fail(client, auth_tokens):
    """Tests bug creation failure when required fields are missing."""
    payload = {'description': 'Missing title'}
    
    resp = client.post('/api/v1/bugs', json=payload, headers=auth_tokens['headers'])
    assert resp.status_code == 400
    
    errors = resp.get_json()['errors']
    assert 'title' in errors
    assert 'message' in resp.get_json()


def test_list_bugs(client, auth_tokens, test_bug, other_user_bug):
    """Tests listing bugs, ensuring only the authenticated user's bugs are shown."""
    resp = client.get('/api/v1/bugs', headers=auth_tokens['headers'])
    assert resp.status_code == 200

    data = resp.get_json()['data']
    meta = resp.get_json()['meta']

    # Assertions for security (authorization)
    assert len(data) == 1
    assert data[0]['id'] == test_bug['id']

    # Assertions for pagination metadata
    assert meta['total_items'] == 1


def test_get_bug_success(client, auth_tokens, test_bug):
    """Tests successful retrieval of an owned bug."""
    url = f'/api/v1/bugs/{test_bug["id"]}'
    resp = client.get(url, headers=auth_tokens['headers'])
    assert resp.status_code == 200
    
    data = resp.get_json()['data']
    assert data['title'] == test_bug['title']
    assert data['user_id'] == 1


def test_get_bug_unauthorized(client, auth_tokens, other_user_bug):
    """Tests failure to retrieve a bug owned by another user (authorization check)."""
    url = f'/api/v1/bugs/{other_user_bug["id"]}'
    resp = client.get(url, headers=auth_tokens['headers'])
    
    # Bug.query.filter_by(id=bug_id, user_id=user_id).one_or_404() should return 404
    assert resp.status_code == 404 
    assert 'Bug not found' in resp.get_json()['message']


def test_update_bug(client, auth_tokens, test_bug, app):
    """Tests bug update with partial data."""
    url = f'/api/v1/bugs/{test_bug["id"]}'
    payload = {'title': 'Updated Title', 'status': 'closed'}
    
    resp = client.put(url, json=payload, headers=auth_tokens['headers'])
    assert resp.status_code == 200
    
    data = resp.get_json()['data']
    assert data['title'] == 'Updated Title'
    assert data['status'] == 'closed'
    assert data['description'] == test_bug['description']

    # Test database persistence
    with app.app_context():
        updated_bug = db.session.get(Bug, test_bug['id']) 
        assert updated_bug.title == 'Updated Title'
        assert updated_bug.status == 'closed'


def test_delete_bug(client, auth_tokens, test_bug, app):
    """Tests successful deletion of an owned bug."""
    bug_id_to_delete = test_bug['id']
    url = f'/api/v1/bugs/{bug_id_to_delete}'
    
    resp = client.delete(url, headers=auth_tokens['headers'])
    assert resp.status_code == 204
    
    # Test database persistence
    with app.app_context():
        assert db.session.get(Bug, bug_id_to_delete) is None
