import unittest

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.activity = "Unregister Test Activity"
        self.email = "student+test@example.com"
        activities[self.activity] = {
            "description": "Test",
            "schedule": "Test",
            "max_participants": 3,
            "participants": [self.email, self.email, "other@example.com"],
        }

    def tearDown(self):
        del activities[self.activity]
        self.client.close()

    def test_unregister_removes_student_and_preserves_others(self):
        response = self.client.delete(
            f"/activities/{self.activity}/signup", params={"email": self.email}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(activities[self.activity]["participants"], ["other@example.com"])
        self.assertEqual(self.client.get("/activities").json()[self.activity]["participants"], ["other@example.com"])

    def test_unknown_student_returns_not_found_without_changes(self):
        response = self.client.delete(
            f"/activities/{self.activity}/signup", params={"email": "missing@example.com"}
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(len(activities[self.activity]["participants"]), 3)

    def test_unknown_activity_returns_not_found(self):
        response = self.client.delete(
            "/activities/Unknown%20Activity/signup", params={"email": self.email}
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(len(activities[self.activity]["participants"]), 3)


if __name__ == "__main__":
    unittest.main()
