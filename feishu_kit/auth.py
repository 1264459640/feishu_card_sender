import time
import requests
import logging

logger = logging.getLogger(__name__)

class TokenManager:
    """
    Manages Feishu tenant_access_token with automatic refreshing.
    """
    def __init__(self, app_id, app_secret):
        self.app_id = app_id
        self.app_secret = app_secret
        self._token = None
        self._expire_at = 0

    def get_token(self):
        """
        Returns a valid tenant_access_token.
        Refreshes if the token is expired or about to expire (within 30 mins).
        """
        # Refresh if expired or will expire in 30 mins (1800 seconds)
        if not self._token or time.time() > self._expire_at - 1800:
            self._refresh_token()
        return self._token

    def _refresh_token(self):
        url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
        payload = {
            "app_id": self.app_id,
            "app_secret": self.app_secret
        }
        try:
            resp = requests.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            if data.get("code") != 0:
                raise Exception(f"Get token failed: {data}")
            
            self._token = data["tenant_access_token"]
            # data['expire'] is in seconds
            self._expire_at = time.time() + data["expire"]
            logger.info(f"Token refreshed, expires in {data['expire']} seconds")
        except Exception as e:
            logger.error(f"Failed to refresh token: {e}")
            raise
