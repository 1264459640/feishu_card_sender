---
name: feishu-card-sender
description: 发送格式化的飞书卡片消息到指定的接收者。当用户需要发送飞书(Lark)消息或构建富文本卡片时调用此 Skill。
metadata: {
  "moltbot": {
    "requires": {
      "env": ["FEISHU_APP_ID", "FEISHU_APP_SECRET"],
      "bins": ["python", "pip"]
    }
  }
}
---

# Feishu Card Sender

本 Skill 用于向飞书（Lark）发送 **交互式卡片（interactive）**。它接收 stdin JSON，自动完成鉴权并调用消息发送接口。

你可能在找：
- 卡片构建与组件用法：查看 [MANUAL.md](./MANUAL.md)
- 交互回调与表单避坑（200530 等）：查看 [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)

## 1. 最少使用方式（推荐：传 card）

前置条件：环境变量已配置 `FEISHU_APP_ID`、`FEISHU_APP_SECRET`。

输入（stdin JSON）最少包含：
- `receive_id`：接收者 ID
- `card`：卡片 JSON 字典（推荐由 `feishu_kit` 的 `Card.to_dict()` 生成）

```json
{
  "receive_id": "ou_xxxxxx",
  "receive_id_type": "open_id",
  "card": {
    "schema": "2.0",
    "header": { "title": { "tag": "plain_text", "content": "项目进度" }, "template": "blue" },
    "config": { "enable_forward": true },
    "body": { "elements": [ { "...": "..." } ] }
  }
}
```

### 1.1 怎么发送（怎么调用本 Skill）

你不需要在代码里“再写一遍发送逻辑”；把上面的 JSON 作为 stdin 传给本 Skill 即可，它会完成鉴权并发送。

<details>
<summary>本地调试（PowerShell，展开）</summary>

```powershell
$env:FEISHU_APP_ID="cli_xxxxxx"
$env:FEISHU_APP_SECRET="secret_xxxxxx"

'{
  "receive_id":"ou_xxxxxx",
  "receive_id_type":"open_id",
  "content":"测试消息"
}' | python .\handler.py
```

使用 `card` 发送（推荐）：

```powershell
'{
  "receive_id":"ou_xxxxxx",
  "receive_id_type":"open_id",
  "card": { "schema":"2.0","header":null,"config":{"enable_forward":true},"body":{"elements":[]} }
}' | python .\handler.py
```

</details>

<details>
<summary>在 Agent/Moltbot 中调用（展开）</summary>

将同样的 JSON 作为本 Skill（`feishu-card-sender`）的输入传入即可。推荐由 Agent 先用 `feishu_kit` 生成 `card`，再把包含 `receive_id`/`receive_id_type`/`card` 的 JSON 交给本 Skill 发送。

</details>

## 2. 参数（需要时再看）

| 参数名 | 类型 | 必填 | 默认值 | 描述 |
| :--- | :--- | :--- | :--- | :--- |
| `receive_id` | string | **是** | - | 接收者的 ID（Open ID / User ID / Chat ID 等）。 |
| `receive_id_type` | string | 否 | `"open_id"` | `open_id`, `user_id`, `union_id`, `email`, `chat_id`。 |
| `card` | object | **否\*** | - | **推荐**：卡片 JSON 字典。提供后会忽略 `content`。 |
| `content` | string | **否\*** | - | Legacy：简单文本内容，仅在未提供 `card` 时使用（支持 Markdown）。 |
| `title` | string | 否 | `"Message from Moltbot"` | Legacy：仅在 `content` 模式下有效。 |

*\* `card` 和 `content` 至少提供一个，优先使用 `card`。*

<details>
<summary>content（简单文本）模式（展开）</summary>

```json
{
  "receive_id": "ou_xxxxxx",
  "receive_id_type": "open_id",
  "title": "简单通知",
  "content": "这是一条简单的文本消息。"
}
```

</details>

---

## 3. Agent 推荐工作流（渐进式）

1. 使用 `feishu_kit` 编写脚本构建卡片
2. 在脚本中读取接收者参数（运行时传入或由环境变量提供）
3. 直接调用发送逻辑发送卡片

```python
import json
import os
from feishu_kit.client import FeishuClient
from feishu_kit.components import Card, ColumnSet, Column, Markdown

card = Card(title="项目进度", title_template="blue")
card.add_element(
    ColumnSet(
        columns=[
            Column(elements=[Markdown("**已完成**\n5")], width="weighted", weight=1),
            Column(elements=[Markdown("**进行中**\n2")], width="weighted", weight=1),
        ],
        flex_mode="none",
    )
)

app_id = os.getenv("FEISHU_APP_ID")
app_secret = os.getenv("FEISHU_APP_SECRET")
receive_id_type = os.getenv("FEISHU_RECEIVE_ID_TYPE", "open_id")
receive_id = os.getenv("FEISHU_RECEIVE_ID") or os.getenv("FEISHU_OPEN_ID", "ou_123")

client = FeishuClient(app_id, app_secret)
resp = client.send_card(receive_id_type=receive_id_type, receive_id=receive_id, card=card)
print(json.dumps(resp, ensure_ascii=False))
```

<details>
<summary>仍然交给本 Skill 发送（展开）</summary>

如果你希望把“发送”统一交给本 Skill（例如便于在 Agent 中复用同一调用方式），可以让脚本仅输出：

```json
{ "receive_id": "ou_123", "receive_id_type": "open_id", "card": { "...": "..." } }
```

然后将该 JSON 作为 stdin 传入本 Skill 即可（见“1.1 怎么发送”）。

</details>

---

## 4. 输出格式（需要时再看）

Skill 会将发送接口的响应透传为 stdout JSON。

<details>
<summary>成功/失败示例（展开）</summary>

成功：

```json
{ "code": 0, "msg": "success", "data": { "message_id": "om_813xxxx..." } }
```

失败（接口返回）：

```json
{ "code": 99991663, "msg": "request body error", "error": "..." }
```

失败（本地参数校验）：

```json
{ "error": "Missing required parameter: either 'card' (json object) or 'content' (string) must be provided" }
```

</details>

<details>
<summary>鉴权说明（展开）</summary>

Skill 内部会自动获取并缓存 `tenant_access_token`，无需手动传 Token。若出现 `Authentication failed`，优先检查环境变量 `FEISHU_APP_ID` / `FEISHU_APP_SECRET`。

</details>
