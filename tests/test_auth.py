import unittest
from unittest.mock import patch, MagicMock
import time
from feishu_kit.auth import TokenManager

class TestTokenManager(unittest.TestCase):
    def setUp(self):
        self.app_id = "test_app_id"
        self.app_secret = "test_app_secret"
        self.manager = TokenManager(self.app_id, self.app_secret)

    @patch("requests.post")
    def test_get_token_success(self, mock_post):
        mock_resp = MagicMock()
        mock_resp.json.return_value = {
            "code": 0,
            "tenant_access_token": "fake_token",
            "expire": 7200
        }
        mock_post.return_value = mock_resp

        token = self.manager.get_token()
        self.assertEqual(token, "fake_token")
        self.assertTrue(self.manager._expire_at > time.time())

    @patch("requests.post")
    def test_get_token_cached(self, mock_post):
        self.manager._token = "cached_token"
        self.manager._expire_at = time.time() + 3600 # Valid for 1 hour
        
        token = self.manager.get_token()
        self.assertEqual(token, "cached_token")
        mock_post.assert_not_called()

    @patch("requests.post")
    def test_get_token_refresh_if_expiring(self, mock_post):
        self.manager._token = "old_token"
        self.manager._expire_at = time.time() + 100 # Expiring in 100s (< 1800s)
        
        mock_resp = MagicMock()
        mock_resp.json.return_value = {
            "code": 0,
            "tenant_access_token": "new_token",
            "expire": 7200
        }
        mock_post.return_value = mock_resp

        token = self.manager.get_token()
        self.assertEqual(token, "new_token")
        mock_post.assert_called_once()

if __name__ == "__main__":
    unittest.main()
