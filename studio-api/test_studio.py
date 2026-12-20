"""Unit tests for the Studio API. Run: python -m unittest discover -s studio-api -p 'test_studio.py'"""
import os
import unittest
from unittest.mock import patch, MagicMock
from fastapi import HTTPException
import app as studio


class StudioTests(unittest.TestCase):
    def test_health(self):
        self.assertEqual(studio.health(), {"status": "ok", "mode": "mock"})

    def test_review_requires_configuration(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(HTTPException) as err:
                studio.ai_review(studio.ReviewRequest(code="x = 1", task="audit"), "")
            self.assertEqual(err.exception.status_code, 503)

    def test_review_rejects_wrong_token(self):
        with patch.dict(os.environ, {"STUDIO_ACCESS_TOKEN": "test", "OPENROUTER_API_KEY": "test"}, clear=True):
            with self.assertRaises(HTTPException) as err:
                studio.ai_review(studio.ReviewRequest(code="x = 1", task="audit"), "Bearer wrong")
            self.assertEqual(err.exception.status_code, 401)

    def test_review_success(self):
        response = MagicMock()
        response.__enter__.return_value.read.return_value = b'{"choices":[{"message":{"content":"Review result"}}]}'
        with patch.dict(os.environ, {"STUDIO_ACCESS_TOKEN": "test", "OPENROUTER_API_KEY": "test"}, clear=True):
            with patch.object(studio, "urlopen", return_value=response) as call:
                result = studio.ai_review(studio.ReviewRequest(code="x = 1", task="fix"), "Bearer test")
                self.assertEqual(result, {"task": "fix", "report": "Review result"})
                self.assertEqual(call.call_count, 1)

    def test_review_provider_failure_releases_lock(self):
        with patch.dict(os.environ, {"STUDIO_ACCESS_TOKEN": "test", "OPENROUTER_API_KEY": "test"}, clear=True):
            with patch.object(studio, "urlopen", side_effect=TimeoutError):
                with self.assertRaises(HTTPException) as err:
                    studio.ai_review(studio.ReviewRequest(code="x = 1", task="audit"), "Bearer test")
                self.assertEqual(err.exception.status_code, 502)
                self.assertTrue(studio.lock.acquire(blocking=False))
                studio.lock.release()

    def test_demo_busy(self):
        studio.lock.acquire()
        try:
            with self.assertRaises(HTTPException) as err:
                studio.demo()
            self.assertEqual(err.exception.status_code, 429)
        finally:
            studio.lock.release()


if __name__ == "__main__":
    unittest.main()
