import unittest
from app import app, users
from bson.objectid import ObjectId

class TestAuth(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_registration_and_login(self):
        # Clean up test user if exists
        test_email = "test_user_unique@example.com"
        if users is not None:
            users.delete_one({"email": test_email})

        # 1. Register test user
        register_payload = {
            "email": test_email,
            "password": "testpassword123",
            "confirm_password": "testpassword123"
        }
        res = self.app.post("/register", data=register_payload, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b"Registration successful", res.data)

        # 2. Login test user
        login_payload = {
            "email": test_email,
            "password": "testpassword123"
        }
        res2 = self.app.post("/login", data=login_payload, follow_redirects=True)
        self.assertEqual(res2.status_code, 200)
        # Should be redirected to home dashboard on success
        self.assertIn(b"home", res2.data or b"")
        self.assertIn(b"Readiness Score", res2.data)

        # Clean up
        if users is not None:
            users.delete_one({"email": test_email})

if __name__ == "__main__":
    unittest.main()
