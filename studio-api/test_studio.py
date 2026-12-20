"""Tests for the minimal Code Error Detector service."""
import unittest
from fastapi.testclient import TestClient
import app as studio


class CodeErrorDetectorTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(studio.app)

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")
        self.assertEqual(response.json()["service"], "code-error-detector")
        self.assertEqual(response.headers.get("cache-control"), "no-store")

    def test_old_ai_and_workspace_routes_are_not_exposed(self):
        for path in ("/ai/models", "/ai/configure", "/ai/status", "/ai/review",
                     "/workspace/repos", "/workspace/tree", "/workspace/file",
                     "/workspace/commit", "/demo"):
            response = self.client.get(path)
            self.assertNotEqual(response.status_code, 200, path)

    def test_site_is_served(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Code Error Detector", response.text)


if __name__ == "__main__":
    unittest.main()
