import pytest


def test_root_redirects_to_activity_page(client):
    # Arrange
    path = "/"

    # Act
    response = client.get(path, follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_activity_details(client):
    # Arrange
    expected = {
        "Test Club": {
            "description": "A test activity",
            "schedule": "Mondays",
            "max_participants": 3,
            "participants": ["existing@example.com"],
        }
    }

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == expected


def test_signup_adds_student(client, activity_data):
    # Arrange
    email = "student+test@example.com"

    # Act
    response = client.post("/activities/Test%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Test Club"}
    assert activity_data["Test Club"]["participants"] == ["existing@example.com", email]


def test_signup_rejects_duplicate(client, activity_data):
    # Arrange
    email = "existing@example.com"

    # Act
    response = client.post("/activities/Test%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert activity_data["Test Club"]["participants"] == [email]


def test_signup_rejects_unknown_activity(client, activity_data):
    # Arrange
    email = "student@example.com"

    # Act
    response = client.post("/activities/Unknown%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
    assert activity_data["Test Club"]["participants"] == ["existing@example.com"]


@pytest.mark.parametrize("method", ["post", "delete"])
def test_signup_endpoint_requires_email(client, activity_data, method):
    # Arrange
    request = getattr(client, method)

    # Act
    response = request("/activities/Test%20Club/signup")

    # Assert
    assert response.status_code == 422
    assert activity_data["Test Club"]["participants"] == ["existing@example.com"]
