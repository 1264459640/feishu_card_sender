import sys
import os

# Add project root to path so we can import feishu_kit
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from feishu_kit.components import Card, Div, Text, Image, Button, SelectStatic, Option, Markdown

def main():
    # 创建一个卡片
    card = Card(title="审批请求: 采购办公用品", title_template="turquoise")
    
    # 添加正文内容
    card.add_element(Div("申请人: **王大锤**", extra = Image(img_key="img_v2_fake_key", alt="头像")))
    
    # 添加多行文本
    card.add_element(Div("申请理由:\n项目组急需一批人体工学椅和显示器支架，以提高开发效率。"))
    
    # 添加分割线 (Markdown 方式模拟，或者飞书有 hr 组件，这里用 Markdown 演示)
    card.add_element(Markdown("---"))
    
    # 添加下拉选择
    options = [
        Option("同意", "approve"),
        Option("拒绝", "reject"),
        Option("转交", "transfer")
    ]
    select = SelectStatic("请选择审批意见", options, value={"action": "audit"})
    card.add_element(Div("审批操作", extra=select))
    
    # 添加按钮组
    btn_approve = Button("快速通过", type="primary", value={"decision": "approve"})
    btn_reject = Button("驳回", type="danger", value={"decision": "reject"})
    
    # 为了演示，我们将两个按钮放在不同的 Div 中，实际卡片开发中可能需要 Action 容器(interactive_container)
    # 目前我们的简单封装暂未实现 Action 容器，但可以通过 Div 的 extra 放一个按钮。
    # 飞书 V2 推荐使用 interactive_container 来放置多个交互元素。
    # 这里简单演示：
    card.add_element(Div("快速操作", extra=btn_approve))
    card.add_element(Div(" ", extra=btn_reject))

    # 生成 JSON
    json_output = card.to_json()
    print("Generated Card JSON:")
    print(json_output)

if __name__ == "__main__":
    main()
