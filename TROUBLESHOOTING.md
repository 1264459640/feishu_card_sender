# 飞书卡片开发避坑指南 (Troubleshooting Guide)

本文档收敛“最常见、最致命”的卡片交互问题，按渐进式揭露组织：先给排查清单，再按需展开原因与示例。

你可能在找：
- 卡片怎么构建与发送：查看 [MANUAL.md](./MANUAL.md)
- 在 Agent/Moltbot 里怎么调用发送能力：查看 [SKILL.md](./SKILL.md)

## 0. 先做三件事（80% 的问题到这里就结束）

1. **回调 3 秒内返回**：耗时逻辑异步化，先回 Toast。
2. **回调返回结构合法**：返回一个字典，常见为 `{"toast": {"type": "...", "content": "..."}}`，且 `content` 不能为空。
3. **Form 内组件都有 `name`**：包括下拉、日期、输入框，提交按钮也建议有 `name`。

---

## 1. Code: 200530（卡片交互响应错误）

症状：飞书客户端操作后提示失败或日志出现 200530，通常表示“服务器认为你的回调响应不合法”。

| 可能原因 | 典型表现 | 解决方案 |
| :--- | :--- | :--- |
| 响应超时 | 业务逻辑稍重就报错 | 将耗时逻辑放入异步线程/队列，先立即返回 Toast |
| 返回结构不合法 | 返回 `None` / `toast.content` 为空 | 确保返回字典，且 `toast.content` 为非空字符串 |
| 表单校验失败 | 点击提交没数据/提交失败 | 检查 Form 内交互组件是否都有 `name` |

<details>
<summary>最小可用回调返回（展开）</summary>

```python
def handler(data) -> dict:
    return {"toast": {"type": "success", "content": "OK"}}
```

</details>

---

## 2. Form（表单）提交：三条硬规则

<details>
<summary>规则 1：所有交互组件必须有 name（展开）</summary>

在 `Form` 容器内，所有参与交互的组件都应设置唯一的 `name`，包括提交按钮。

错误示例：

```python
SelectStatic(placeholder="请选择", options=[...])
Button("提交", action_type="form_submit")
```

正确示例：

```python
SelectStatic(name="phase_select", placeholder="请选择", options=[...])
Button("提交", action_type="form_submit", name="btn_submit")
```

</details>

<details>
<summary>规则 2：提交按钮必须是 form_submit（展开）</summary>

要触发表单提交：
- 按钮必须位于 `Form(elements=[...])` 的 `elements` 内（可直接子元素或被容器包裹）
- 按钮必须设置 `action_type="form_submit"`

</details>

<details>
<summary>规则 3：读取 form_value 必须做空值保护（展开）</summary>

```python
form_values = event.action.form_value or {}
summary = form_values.get("summary")
```

</details>

---

## 3. WebSocket 长连接：收不到事件时的检查清单

1. **后台模式**：开发者后台“事件订阅”切到“长连接”
2. **订阅事件**：手动添加 `card.action.trigger`
3. **权限**：确认已开通 `im:message` 相关权限

代码模板与更完整说明见 [MANUAL.md](./MANUAL.md) 的“处理交互回调（WebSocket）”章节。

---

## 4. 调试技巧（从快到慢）

1. **极简测试法**：先做“一个输入 + 一个提交按钮 + 立即返回 Toast”的最小链路，确认事件能到达。
2. **打印原始事件**：在回调入口打印 `data.event`，确认飞书传回字段是否符合预期。
3. **隔离问题范围**：如果只在表单提交出错，优先检查 `name`、`form_submit`、`form_value` 解析。
