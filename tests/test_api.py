
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_homepage():
    response = client.get("/")
    assert response.status_code == 200


def test_create_user():
    response = client.post(
        "/users",
        json={"name": "Automated Test User"}
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Automated Test User"
    assert "id" in response.json()


def test_get_missing_user():
    response = client.get("/users/999999")

    assert response.status_code == 404


def test_pantry_operations():
    user_response = client.post(
        "/users",
        json={"name": "Pantry Test User"}
    )

    user_id = user_response.json()["id"]

    add_response = client.post(
        f"/users/{user_id}/pantry",
        json={"ingredient": "chicken"}
    )

    assert add_response.status_code == 200

    pantry_response = client.get(
        f"/users/{user_id}/pantry"
    )

    assert pantry_response.status_code == 200
    assert "chicken" in pantry_response.json()["ingredients"]

    delete_response = client.delete(
        f"/users/{user_id}/pantry/chicken"
    )

    assert delete_response.status_code == 200


def test_update_preferences():
    user_response = client.post(
        "/users",
        json={"name": "Preferences Test User"}
    )

    user_id = user_response.json()["id"]

    response = client.put(
        f"/users/{user_id}/prefs",
        json={
            "dietary_preferences": "vegetarian",
            "disliked_ingredients": "mushrooms",
            "preferred_meals": "dinner"
        }
    )

    assert response.status_code == 200


def test_get_empty_recipe_search():
    response = client.get("/recipes?ingredient=chicken")

    assert response.status_code == 200
    assert "recipes" in response.json()
