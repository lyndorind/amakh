from fastapi.testclient import TestClient

from src.my_rest_api.main import app

client = TestClient(app)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the REST API"}

def test_get_items():
    response = client.get("/items")

    assert response.status_code == 200
    assert response.json() == [
        {"item_id": 1, "name": "Double Espresso"},
        {"item_id": 2, "name": "Sleepless Night"},
        {"item_id": 3, "name": "Successful Git Push"},
    ]

def test_items_rejects_post():
    response = client.post("/items")

    assert response.status_code == 405