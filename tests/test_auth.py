def test_signup_login(client, app):
    resp = client.post('/api/v1/auth/signup', json={'username': 'test', 'email': 'test@example.com', 'password': 'pass'})
    assert resp.status_code == 201

    resp = client.post('/api/v1/auth/login', json={'username': 'test', 'password': 'pass'})
    assert resp.status_code == 200
    token = resp.get_json()['data']['token']

    # Test invalid
    resp = client.post('/api/v1/auth/login', json={'username': 'test', 'password': 'wrong'})
    assert resp.status_code == 401
