import pytest

@pytest.mark.asyncio
async def test_register_and_login(client):
    # register
    resp = await client.post("/auth/register", json={"email": "test@example.com", "password": "123456"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "test@example.com"
    assert "id" in data
    user_id = data["id"]

    # duplicate
    resp = await client.post("/auth/register", json={"email": "test@example.com", "password": "123456"})
    assert resp.status_code == 409

    # login
    resp = await client.post("/auth/login", data={"username": "test@example.com", "password": "123456"})
    assert resp.status_code == 200
    token = resp.json()["access_token"]
    assert token

    # get me
    resp = await client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    me = resp.json()
    assert me["id"] == user_id
    assert me["email"] == "test@example.com"

@pytest.mark.asyncio
async def test_login_invalid(client):
    resp = await client.post("/auth/login", data={"username": "missing@example.com", "password": "xxx"})
    assert resp.status_code == 401

@pytest.mark.asyncio
async def test_me_unauthorized(client):
    resp = await client.get("/auth/me")
    assert resp.status_code == 401