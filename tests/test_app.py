import unittest

from fastapi import HTTPException

from src.app import (
    activities,
    signup_for_activity,
    unregister_from_activity,
)


class SignupCapacityTests(unittest.TestCase):
    def setUp(self):
        self.activity_name = "Capacity Test Activity"
        activities[self.activity_name] = {
            "max_participants": 2,
            "participants": ["existing@mergington.edu"],
        }
        self.addCleanup(activities.pop, self.activity_name, None)

    def test_signup_fills_last_available_spot(self):
        response = signup_for_activity(
            self.activity_name, "new@mergington.edu"
        )

        self.assertIn(
            "new@mergington.edu",
            activities[self.activity_name]["participants"],
        )
        self.assertIn("Signed up", response["message"])

    def test_signup_is_rejected_when_activity_is_full(self):
        activities[self.activity_name]["participants"].append(
            "another@mergington.edu"
        )

        with self.assertRaises(HTTPException) as error:
            signup_for_activity(self.activity_name, "new@mergington.edu")

        self.assertEqual(error.exception.status_code, 400)
        self.assertEqual(error.exception.detail, "Activity is full")
        self.assertEqual(
            len(activities[self.activity_name]["participants"]), 2
        )

    def test_unregistering_frees_a_spot(self):
        activities[self.activity_name]["participants"].append(
            "another@mergington.edu"
        )

        unregister_from_activity(
            self.activity_name, "another@mergington.edu"
        )
        response = signup_for_activity(
            self.activity_name, "new@mergington.edu"
        )

        self.assertIn(
            "new@mergington.edu",
            activities[self.activity_name]["participants"],
        )
        self.assertIn("Signed up", response["message"])

    def test_duplicate_signup_remains_rejected(self):
        with self.assertRaises(HTTPException) as error:
            signup_for_activity(
                self.activity_name, "existing@mergington.edu"
            )

        self.assertEqual(error.exception.status_code, 400)
        self.assertEqual(
            error.exception.detail, "Student is already signed up"
        )


if __name__ == "__main__":
    unittest.main()
