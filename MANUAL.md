# 飞书卡片开发工具包 (Feishu Card Kit) 使用手册

本手册聚焦于如何使用 `feishu_kit` 构建符合飞书 **JSON 2.0** 标准的消息卡片、发送消息，以及在需要时处理交互回调。内容采用渐进式揭露：先给最短路径，再按需展开细节。

你可能在找：
- 只想“把卡片发出去”：查看 [SKILL.md](./SKILL.md)
- 表单/交互回调报错与避坑：查看 [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)

## 目录
- [1. 一分钟上手](#1-一分钟上手)
- [2. 卡片结构（只记三件事）](#2-卡片结构只记三件事)
- [3. 构建卡片（从常用到高级）](#3-构建卡片从常用到高级)
- [4. 组件速查（按需展开）](#4-组件速查按需展开)
- [5. 发送消息](#5-发送消息)
- [6. 处理交互回调（WebSocket）](#6-处理交互回调websocket)
- [7. 常见问题](#7-常见问题)

---

## 1. 一分钟上手

最短路径：用 `feishu_kit` 生成卡片 JSON（`card.to_dict()`），再交给发送端（`FeishuClient.send_card` 或 Skill）发送。

```python
import os
from feishu_kit.client import FeishuClient
from feishu_kit.components import Card, Div, Markdown

card = Card(title="Hello Feishu")
card.add_element(Div("这是一张使用 Python 构建的飞书卡片"))
card.add_element(Markdown("支持 **Markdown** 与链接：https://open.feishu.cn"))

client = FeishuClient(os.getenv("FEISHU_APP_ID"), os.getenv("FEISHU_APP_SECRET"))
resp = client.send_card(receive_id_type="open_id", receive_id="ou_xxxxxx", card=card)
print(resp)
```

<details>
<summary>安装与依赖（展开）</summary>

将 `feishu_kit` 文件夹复制到你的项目根目录，并安装依赖：

```bash
pip install requests
```

如果你要运行回调示例，额外安装：

```bash
pip install flask lark-oapi
```

</details>

---

## 2. 卡片结构（只记三件事）

1. `schema` 必须是 `"2.0"`
2. 正文组件在 `body.elements`
3. `feishu_kit.components.Card.to_dict()` 会生成标准结构，无需手写 JSON

<details>
<summary>JSON 2.0 结构速览（展开）</summary>

```json
{
  "schema": "2.0",
  "header": { "...": "..." },
  "config": { "...": "..." },
  "body": { "elements": [ { "...": "..." } ] },
  "card_link": { "...": "..." }
}
```

</details>

---

## 3. 构建卡片（从常用到高级）

常用模式：`Card(title=...)` + `add_element(...)`，用 `Div/Markdown` 先把内容跑通，再逐步加布局、交互、样式。

```python
from feishu_kit.components import Card, Div, Markdown, HR

card = Card(title="项目日报", title_template="blue")
card.add_element(Markdown("**今日进展**\n- 完成 A\n- 修复 B"))
card.add_element(HR())
card.add_element(Div("下一步：推进 C"))
```

<details>
<summary>配置 config（展开）</summary>

```python
from feishu_kit.components import Card

card = Card()
card.set_config(
    enable_forward=True,
    update_multi=True,
    streaming_mode=True,
    width_mode="fill",
    summary={"content": "摘要信息"},
    style={
        "text_size": {
            "cus-0": {"default": "medium", "mobile": "large"}
        },
        "color": {
            "cus-0": {"light_mode": "#ff0000", "dark_mode": "#aa0000"}
        }
    }
)
```

</details>

<details>
<summary>高级标题 header（展开）</summary>

```python
card.set_header(
    title="审批任务通知",
    subtitle="请在 24 小时内处理",
    template="blue",
    icon={"tag": "standard_icon", "token": "token_123"},
    text_tag_list=[
        {"tag": "text_tag", "text": {"tag": "plain_text", "content": "紧急"}, "color": "red"}
    ]
)
```

</details>

<details>
<summary>布局与表单（展开）</summary>

```python
from feishu_kit.components import Column, ColumnSet, Div, Form, Input, Button

col1 = Column(elements=[Div("左侧内容")], width="weighted", weight=1)
col2 = Column(elements=[Div("右侧内容")], width="weighted", weight=2)
card.add_element(ColumnSet(columns=[col1, col2], flex_mode="none"))

card.add_element(
    Form(
        name="form_1",
        elements=[
            Input(name="reason", placeholder="请输入理由"),
            Button("提交", action_type="form_submit", name="btn_submit")
        ]
    )
)
```

表单与交互的常见坑集中在 `name`、超时与回调返回格式，直接看 [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)。

</details>

---

## 4. 组件速查（按需展开）

<details>
<summary>基础组件（Div / Markdown / Image / HR）</summary>

```python
from feishu_kit.components import Div, Markdown, Image, HR, Button

Div(content="普通文本内容", extra=Button("点击我"))
Markdown("**加粗** [链接](https://feishu.cn)")
Image(img_key="img_xxx", alt="图片描述", mode="fit_horizontal")
HR()
```

</details>

<details>
<summary>布局组件（Column / ColumnSet / Form）</summary>

```python
from feishu_kit.components import Column, ColumnSet, Div, Form, Input

col1 = Column(elements=[Div("左侧内容")], width="weighted", weight=1)
col2 = Column(elements=[Div("右侧内容")], width="weighted", weight=2)
ColumnSet(columns=[col1, col2], flex_mode="none")

Form(name="form_1", elements=[Input(name="reason", placeholder="请输入理由")])
```

</details>

<details>
<summary>交互组件（Button / SelectStatic / Input / DatePicker）</summary>

```python
from feishu_kit.components import Button, SelectStatic, Option, Input, DatePicker

Button(text="批准", type="primary", value={"action": "approve", "id": "123"})
SelectStatic(
    name="phase_select",
    placeholder="请选择",
    options=[Option(text="选项A", value="a"), Option(text="选项B", value="b")]
)
Input(name="summary", placeholder="请输入")
DatePicker(name="date", placeholder="选择日期")
```

</details>

---

## 5. 发送消息

`feishu_kit` 提供 `FeishuClient` 发送卡片；如果你在 Moltbot/Agent 环境中使用，推荐直接调用 Skill 并传入 `card` 对象（见 [SKILL.md](./SKILL.md)）。

```python
from feishu_kit.client import FeishuClient
import os

client = FeishuClient(os.getenv("FEISHU_APP_ID"), os.getenv("FEISHU_APP_SECRET"))
response = client.send_card(receive_id_type="open_id", receive_id="ou_xxxxxx", card=card)
print(response)
```

---

## 6. 处理交互回调（WebSocket）

只有当你的卡片包含按钮/表单等交互时才需要。核心要点：
- 订阅 `card.action.trigger` 事件
- 回调必须在 3 秒内返回
- 返回必须是字典（常见 `toast` / `card`）

更完整的避坑与错误码说明见 [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)。

<details>
<summary>lark-oapi WebSocket 回调示例（展开）</summary>

```python
import lark_oapi as lark
from lark_oapi.ws import Client as WSClient

def do_interactive_card(data: lark.CardActionTrigger) -> dict:
    event = data.event
    action_value = event.action.value
    form_values = event.action.form_value or {}

    try:
        return {"toast": {"type": "success", "content": "操作成功"}}
    except Exception:
        return {"toast": {"type": "error", "content": "系统繁忙"}}

def main():
    event_handler = lark.EventDispatcherHandler.builder("", "") \
        .register_p2_card_action_trigger(do_interactive_card) \
        .build()
    client = WSClient("YOUR_APP_ID", "YOUR_APP_SECRET", event_handler=event_handler, log_level=lark.LogLevel.INFO)
    client.start()

if __name__ == "__main__":
    main()
```

</details>

---

## 7. 常见问题

**Q: 为什么卡片显示“请升级客户端”？**  
A: 确保飞书客户端版本在 7.20 以上，JSON 2.0 依赖新版客户端支持。

**Q: 如何获取 img_key？**  
A: 需要调用飞书开放平台的“上传图片”接口获取 `image_key`。

**Q: 报错 `invalid receive_id`？**  
A: 检查 `receive_id_type` 是否与传入的 ID 类型匹配（例如 `open_id` 通常是 `ou_` 开头）。
