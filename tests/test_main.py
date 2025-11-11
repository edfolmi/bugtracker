def test_homepage_loads(client):
    """
    GIVEN a test client (from conftest.py)
    WHEN the '/' page is requested
    THEN check the response is valid
    """
    response = client.get('/')
    assert response.status_code == 200
