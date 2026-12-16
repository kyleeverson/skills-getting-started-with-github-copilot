def test_unregister_removes_student_and_preserves_others(client, activity_data):
    # Arrange
    email = "student+test@example.com"
    activity_data["Test Club"]["participants"] = [email, email, "other@example.com"]

    # Act
    response = client.delete("/activities/Test%20Club/signup", params={"email": email})
    activities_response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from Test Club"}
    assert activity_data["Test Club"]["participants"] == ["other@example.com"]
    assert activities_response.json()["Test Club"]["participants"] == ["other@example.com"]


def test_unregister_unknown_student_returns_not_found(client, activity_data):
    # Arrange
    email = "missing@example.com"

    # Act
    response = client.delete("/activities/Test%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student not signed up for this activity"
    assert activity_data["Test Club"]["participants"] == ["existing@example.com"]


def test_unregister_unknown_activity_returns_not_found(client, activity_data):
    # Arrange
    email = "existing@example.com"

    # Act
    response = client.delete("/activities/Unknown%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
    assert activity_data["Test Club"]["participants"] == [email]
