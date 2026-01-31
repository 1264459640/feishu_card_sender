# Feishu Card Sender / Feishu Card Kit

一个用于构建并发送飞书（Lark）消息卡片（JSON 2.0 / interactive）的 Python 工具包与 Skill。

本目录同时包含：
- `feishu_kit/`：卡片构建组件与发送客户端（可直接在你的 Python 项目中引用）
- `handler.py` + `skill.json`：面向 Moltbot/Agent 的 Skill 入口（stdin JSON → 发送消息）

## 功能

- Python 代码构建飞书卡片 JSON 2.0（避免手写 JSON）
- 使用 App ID / App Secret 自动鉴权并发送消息卡片
- 支持简单文本模式（legacy）与卡片模式（推荐）
- 附带示例与测试用例

## 快速开始

前置条件：已在环境变量配置 `FEISHU_APP_ID`、`FEISHU_APP_SECRET`。

### 1) 运行示例

- 生成卡片 JSON：`examples/1_generate_json.py`
- 发送消息：`examples/2_send_message.py`
- 集成式 Bot/回调示例：`examples/3_integrated_bot.py`

### 2) 作为 Skill 使用（stdin JSON → 发送）

```powershell
$env:FEISHU_APP_ID="cli_xxxxxx"
$env:FEISHU_APP_SECRET="secret_xxxxxx"

'{
  "receive_id":"ou_xxxxxx",
  "receive_id_type":"open_id",
  "card": { "schema":"2.0","header":null,"config":{"enable_forward":true},"body":{"elements":[]} }
}' | python .\handler.py
```

## 文档

- 卡片怎么构建与发送：[MANUAL.md](./MANUAL.md)
- Skill 如何调用与参数说明：[SKILL.md](./SKILL.md)
- 常见错误与避坑：[TROUBLESHOOTING.md](./TROUBLESHOOTING.md)

## 依赖与安装

Python 依赖见 [requirements.txt](./requirements.txt)。通常至少需要：
- `requests`（发送消息/鉴权）

如需运行回调/服务端示例，可能需要额外依赖（以示例为准）。

## 测试

```powershell
python -m pytest -q
```

## 目录结构

- `feishu_kit/`：核心库（auth/client/components）
- `examples/`：示例脚本
- `tests/`：单元测试
- `handler.py`：Skill 入口（读取 stdin JSON 并发送）

