from typing import List, Optional, Union, Dict, Any
import json

class Component:
    def to_dict(self) -> Dict[str, Any]:
        raise NotImplementedError

class Text(Component):
    def __init__(self, content: str, tag: str = "plain_text", lines: int = None):
        self.content = content
        self.tag = tag
        self.lines = lines

    def to_dict(self):
        d = {"tag": self.tag, "content": self.content}
        if self.lines:
            d["lines"] = self.lines
        return d

class Element(Component):
    pass

class Div(Element):
    def __init__(self, content: Union[str, Text], extra: Component = None):
        if isinstance(content, str):
            self.text = Text(content)
        else:
            self.text = content
        self.extra = extra

    def to_dict(self):
        d = {
            "tag": "div",
            "text": self.text.to_dict()
        }
        if self.extra:
            d["extra"] = self.extra.to_dict()
        return d

class Markdown(Element):
    def __init__(self, content: str):
        self.content = content
    
    def to_dict(self):
        return {
            "tag": "markdown",
            "content": self.content
        }

class Image(Element):
    def __init__(self, img_key: str, alt: str = "", mode: str = "fit_horizontal", preview: bool = False):
        self.img_key = img_key
        self.alt = alt
        self.mode = mode
        self.preview = preview

    def to_dict(self):
        return {
            "tag": "img",
            "img_key": self.img_key,
            "alt": {"tag": "plain_text", "content": self.alt},
            "mode": self.mode,
            "preview": self.preview
        }

class HR(Element):
    def to_dict(self):
        return {"tag": "hr"}

class Person(Element):
    def __init__(self, user_id: str, size: str = "medium"):
        self.user_id = user_id
        self.size = size
    
    def to_dict(self):
        return {
            "tag": "person",
            "user_id": self.user_id,
            "size": self.size
        }

class Button(Component):
    def __init__(self, text: str, url: str = None, multi_url: Dict[str, str] = None, type: str = "default", value: Dict = None, action_type: str = None, name: str = None):
        self.text = Text(text)
        self.url = url
        self.multi_url = multi_url
        self.type = type
        self.value = value
        self.action_type = action_type
        self.name = name

    def to_dict(self):
        d = {
            "tag": "button",
            "text": self.text.to_dict(),
            "type": self.type
        }
        if self.url:
            d["url"] = self.url
        if self.multi_url:
            d["multi_url"] = self.multi_url
        if self.value:
            d["value"] = self.value
        if self.action_type:
            d["action_type"] = self.action_type
        if self.name:
            d["name"] = self.name
        return d

class Option:
    def __init__(self, text: str, value: str):
        self.text = text
        self.value = value
    
    def to_dict(self):
        return {
            "text": {"tag": "plain_text", "content": self.text},
            "value": self.value
        }

class SelectStatic(Component):
    def __init__(self, placeholder: str, options: List[Option], name: str = None, value: Dict = None, initial_option: str = None):
        self.placeholder = Text(placeholder)
        self.options = options
        self.name = name
        self.value = value
        self.initial_option = initial_option
    
    def to_dict(self):
        d = {
            "tag": "select_static",
            "placeholder": self.placeholder.to_dict(),
            "options": [opt.to_dict() for opt in self.options]
        }
        if self.name:
            d["name"] = self.name
        if self.value:
            d["value"] = self.value
        if self.initial_option:
            d["initial_option"] = self.initial_option
        return d

class Input(Component):
    def __init__(self, name: str, placeholder: str, default_value: str = None):
        self.name = name
        self.placeholder = Text(placeholder)
        self.default_value = default_value

    def to_dict(self):
        d = {
            "tag": "input",
            "name": self.name,
            "placeholder": self.placeholder.to_dict()
        }
        if self.default_value:
            d["default_value"] = self.default_value
        return d

class DatePicker(Component):
    def __init__(self, name: str, placeholder: str, initial_date: str = None):
        self.name = name
        self.placeholder = Text(placeholder)
        self.initial_date = initial_date

    def to_dict(self):
        d = {
            "tag": "date_picker",
            "name": self.name,
            "placeholder": self.placeholder.to_dict()
        }
        if self.initial_date:
            d["initial_date"] = self.initial_date
        return d

class Overflow(Component):
    def __init__(self, options: List[Option], value: Dict = None):
        self.options = options
        self.value = value

    def to_dict(self):
        d = {
            "tag": "overflow",
            "options": [opt.to_dict() for opt in self.options]
        }
        if self.value:
            d["value"] = self.value
        return d

class InteractiveContainer(Element):
    def __init__(self, elements: List[Component]):
        self.elements = elements
    
    def to_dict(self):
        return {
            "tag": "interactive_container",
            "elements": [e.to_dict() for e in self.elements]
        }

class Form(Element):
    def __init__(self, name: str, elements: List[Component], value: Dict = None):
        self.name = name
        self.elements = elements
        self.value = value
    
    def to_dict(self):
        d = {
            "tag": "form",
            "name": self.name,
            "elements": [e.to_dict() for e in self.elements]
        }
        if self.value:
            d["value"] = self.value
        return d

class Column(Element):
    def __init__(self, elements: List[Element], width: str = "weighted", weight: int = 1):
        self.elements = elements
        self.width = width
        self.weight = weight

    def to_dict(self):
        return {
            "tag": "column",
            "width": self.width,
            "weight": self.weight,
            "elements": [e.to_dict() for e in self.elements]
        }

class ColumnSet(Element):
    def __init__(self, columns: List[Column], flex_mode: str = "none", background_style: str = "default"):
        self.columns = columns
        self.flex_mode = flex_mode
        self.background_style = background_style

    def to_dict(self):
        return {
            "tag": "column_set",
            "flex_mode": self.flex_mode,
            "background_style": self.background_style,
            "columns": [c.to_dict() for c in self.columns]
        }

class Note(Element):
    def __init__(self, content: str):
        self.content = content
    
    def to_dict(self):
        return {
            "tag": "plain_text",
            "content": self.content
        }

class Card:
    def __init__(self, title: str = None, title_template: str = "blue"):
        self.schema = "2.0"
        self.header = None
        if title:
            self.header = {
                "title": {"tag": "plain_text", "content": title},
                "template": title_template
            }
        self.elements: List[Element] = []
        self.config = {"enable_forward": True}
        self.card_link = None
        self.note = None

    def set_config(self, 
                   enable_forward: bool = True, 
                   update_multi: bool = True,
                   streaming_mode: bool = None,
                   summary: Dict[str, Any] = None,
                   locales: List[str] = None,
                   width_mode: str = None,
                   use_custom_translation: bool = None,
                   enable_forward_interaction: bool = None,
                   style: Dict[str, Any] = None):
        # 飞书卡片2.0规范：config对象中字段不应直接更新到默认字典，避免污染
        # 同时，部分字段如 streaming_mode 可能有特定版本要求
        # 这里仅做简单映射，保持灵活性
        
        self.config["enable_forward"] = enable_forward
        self.config["update_multi"] = update_multi
        
        if streaming_mode is not None:
            self.config["streaming_mode"] = streaming_mode
        if summary:
            self.config["summary"] = summary
        if locales:
            self.config["locales"] = locales
        if width_mode:
            self.config["width_mode"] = width_mode
        if use_custom_translation is not None:
            self.config["use_custom_translation"] = use_custom_translation
        if enable_forward_interaction is not None:
            self.config["enable_forward_interaction"] = enable_forward_interaction
        if style:
            self.config["style"] = style
            
        return self
    
    def set_header(self, 
                   title: str, 
                   subtitle: str = None, 
                   template: str = "blue", 
                   icon: Dict[str, Any] = None, 
                   text_tag_list: List[Dict[str, Any]] = None,
                   i18n_text_tag_list: Dict[str, List[Dict[str, Any]]] = None):
        
        header = {
            "title": {"tag": "plain_text", "content": title},
            "template": template
        }
        
        if subtitle:
            header["subtitle"] = {"tag": "plain_text", "content": subtitle}
        if icon:
            header["icon"] = icon
        if text_tag_list:
            header["text_tag_list"] = text_tag_list
        if i18n_text_tag_list:
            header["i18n_text_tag_list"] = i18n_text_tag_list
            
        self.header = header
        return self

    def set_card_link(self, url: str, android_url: str = None, ios_url: str = None, pc_url: str = None):
        self.card_link = {"url": url}
        if android_url: self.card_link["android_url"] = android_url
        if ios_url: self.card_link["ios_url"] = ios_url
        if pc_url: self.card_link["pc_url"] = pc_url
        return self

    def set_note(self, content: str):
        self.note = {
            "elements": [{"tag": "plain_text", "content": content}]
        }
        return self

    def add_element(self, element: Element):
        self.elements.append(element)
        return self

    def to_dict(self):
        d = {
            "schema": self.schema,
            "header": self.header,
            "config": self.config,
            "body": {
                "elements": [e.to_dict() for e in self.elements]
            }
        }
        if self.card_link:
            d["card_link"] = self.card_link
        if self.note:
            d["note"] = self.note
        return d
    
    def to_json(self):
        return json.dumps(self.to_dict(), ensure_ascii=False)
