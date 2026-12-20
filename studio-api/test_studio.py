"""Tests for the minimal Code Error Detector service."""
import unittest
from pathlib import Path
from fastapi import Response
import app as studio


class CodeErrorDetectorTests(unittest.TestCase):
    def test_health(self):
        response = Response()
        result = studio.health(response)
        self.assertEqual(result, {"status": "ok", "service": "code-error-detector"})
        self.assertEqual(response.headers.get("cache-control"), "no-store")

    def test_old_ai_workspace_and_demo_routes_are_not_exposed(self):
        paths = {route.path for route in studio.app.routes}
        for path in ("/ai/models", "/ai/configure", "/ai/status", "/ai/review",
                     "/workspace/repos", "/workspace/tree", "/workspace/file",
                     "/workspace/commit", "/demo"):
            self.assertNotIn(path, paths)

    def test_site_entrypoint_exists(self):
        self.assertTrue((Path(__file__).resolve().parent.parent / "docs" / "index.html").is_file())


if __name__ == "__main__":
    unittest.main()
