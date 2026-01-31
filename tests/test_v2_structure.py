import unittest
import json
from feishu_kit.components import Card, Div, Text

class TestCardV2Structure(unittest.TestCase):
    def test_card_v2_full_features(self):
        # Initialize card
        card = Card()
        
        # Test Config
        card.set_config(
            streaming_mode=True,
            summary={"content": "Summary content"},
            width_mode="fill",
            enable_forward_interaction=True,
            style={
                "text_size": {
                    "cus-0": {
                        "default": "medium",
                        "pc": "medium",
                        "mobile": "large"
                    }
                }
            }
        )
        
        # Test Header
        card.set_header(
            title="Main Title",
            subtitle="Subtitle",
            template="red",
            icon={"tag": "standard_icon", "token": "token_123"},
            text_tag_list=[{"tag": "text_tag", "text": {"tag": "plain_text", "content": "Tag1"}, "color": "red"}]
        )
        
        # Test Body
        card.add_element(Div("Hello World"))
        
        # Generate Dict
        card_dict = card.to_dict()
        
        # Assertions
        self.assertEqual(card_dict["schema"], "2.0")
        
        # Config Assertions
        config = card_dict["config"]
        self.assertTrue(config["streaming_mode"])
        self.assertEqual(config["summary"]["content"], "Summary content")
        self.assertEqual(config["width_mode"], "fill")
        self.assertTrue(config["enable_forward_interaction"])
        self.assertIn("style", config)
        
        # Header Assertions
        header = card_dict["header"]
        self.assertEqual(header["title"]["content"], "Main Title")
        self.assertEqual(header["subtitle"]["content"], "Subtitle")
        self.assertEqual(header["template"], "red")
        self.assertEqual(header["icon"]["token"], "token_123")
        self.assertEqual(header["text_tag_list"][0]["text"]["content"], "Tag1")
        
        # Body Assertions
        self.assertIn("body", card_dict)
        self.assertEqual(len(card_dict["body"]["elements"]), 1)
        self.assertEqual(card_dict["body"]["elements"][0]["tag"], "div")

if __name__ == "__main__":
    unittest.main()
