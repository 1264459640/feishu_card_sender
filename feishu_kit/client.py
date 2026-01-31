import requests
import json
import logging
from .auth import TokenManager
from .components import Card

logger = logging.getLogger(__name__)

class FeishuClient:
    def __init__(self, app_id, app_secret):
        self.token_manager = TokenManager(app_id, app_secret)
        self.base_url = "https://open.feishu.cn/open-apis"

    def send_card(self, receive_id_type, receive_id, card):
        """
        Sends a card message to a user or chat.
        
        Args:
            receive_id_type (str): 'open_id', 'user_id', 'union_id', 'email', or 'chat_id'
            receive_id (str): The ID value
            card (Card or dict): The card object or dict to send
        
        Returns:
            dict: The API response
        """
        try:
            token = self.token_manager.get_token()
        except Exception as e:
            return {"code": -1, "msg": f"Authentication failed: {str(e)}"}

        url = f"{self.base_url}/im/v1/messages"
        params = {"receive_id_type": receive_id_type}
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json; charset=utf-8"
        }
        
        # Serialize card to string as per requirements
        if isinstance(card, dict):
            card_dict = card
        else:
            card_dict = card.to_dict()
            
        content = json.dumps(card_dict, ensure_ascii=False)
        
        body = {
            "receive_id": receive_id,
            "msg_type": "interactive",
            "content": content
        }

        try:
            resp = requests.post(url, params=params, headers=headers, json=body)
            return resp.json()
        except Exception as e:
            logger.error(f"Failed to send message: {e}")
            return {"code": -2, "msg": f"Network error: {str(e)}"}
