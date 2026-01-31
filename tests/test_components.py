import unittest
import json
from feishu_kit.components import Card, Div, Text, Image, Button, SelectStatic, Option

class TestComponents(unittest.TestCase):
    def test_card_structure(self):
        card = Card(title="Test Card")
        card.add_element(Div("Hello"))
        
        d = card.to_dict()
        self.assertEqual(d["schema"], "2.0")
        self.assertEqual(d["header"]["title"]["content"], "Test Card")
        self.assertEqual(len(d["body"]["elements"]), 1)
        self.assertEqual(d["body"]["elements"][0]["tag"], "div")

    def test_div_component(self):
        div = Div("Content", extra=Button("Click"))
        d = div.to_dict()
        self.assertEqual(d["tag"], "div")
        self.assertEqual(d["text"]["content"], "Content")
        self.assertEqual(d["extra"]["tag"], "button")

    def test_image_component(self):
        img = Image(img_key="img_123", alt="Alt Text")
        d = img.to_dict()
        self.assertEqual(d["tag"], "img")
        self.assertEqual(d["img_key"], "img_123")
        self.assertEqual(d["alt"]["content"], "Alt Text")

    def test_select_component(self):
        opts = [Option("A", "a"), Option("B", "b")]
        sel = SelectStatic("Choose", opts)
        d = sel.to_dict()
        self.assertEqual(d["tag"], "select_static")
        self.assertEqual(d["placeholder"]["content"], "Choose")
        self.assertEqual(len(d["options"]), 2)
        self.assertEqual(d["options"][0]["value"], "a")

    def test_json_output(self):
        card = Card("JSON Test")
        card.add_element(Div("Text"))
        json_str = card.to_json()
        self.assertIn('"schema": "2.0"', json_str)
        self.assertIn('"tag": "div"', json_str)

if __name__ == "__main__":
    unittest.main()
