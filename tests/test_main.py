import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.auth import create_access_token  
import uuid
client = TestClient(app)


def get_token():
    return create_access_token({"sub": "testuser"})


def test_register_user():
    unique_username = f"testuser_{uuid.uuid4().hex[:6]}"
    response = client.post(
        "/register/",
        json={"username": unique_username, "password": "testpassword"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == unique_username
    assert "id" in data


def test_login_user():
    response = client.post(
        "/token", data={"username": "testuser", "password": "testpassword"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_create_item():
    response = client.post(
        "/items/",
        json={"title": "Test Item", "description": "A test item"},
        headers={"Authorization": f"Bearer {get_token()}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Item"
    assert data["description"] == "A test item"


def test_read_items():
    response = client.get(
        "/items/",
        headers={"Authorization": f"Bearer {get_token()}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_update_item():
    create_response = client.post(
        "/items/",
        json={"title": "Old Item", "description": "Old description"},
        headers={"Authorization": f"Bearer {get_token()}"}
    )
    item_id = create_response.json()["id"]

    update_response = client.put(
        f"/items/{item_id}/",
        json={"title": "Updated Item", "description": "Updated description"},
        headers={"Authorization": f"Bearer {get_token()}"}
    )
    assert update_response.status_code == 200
    data = update_response.json()
    assert data["title"] == "Updated Item"
    assert data["description"] == "Updated description"


def test_delete_item():
    create_response = client.post(
        "/items/",
        json={"title": "Item to Delete", "description": "To be deleted"},
        headers={"Authorization": f"Bearer {get_token()}"}
    )
    item_id = create_response.json()["id"]

    delete_response = client.delete(
        f"/items/{item_id}/",
        headers={"Authorization": f"Bearer {get_token()}"}
    )
    assert delete_response.status_code == 200
    data = delete_response.json()
    assert data["title"] == "Item to Delete"
    assert data["description"] == "To be deleted"
