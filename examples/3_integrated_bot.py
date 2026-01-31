import json
import logging
import time
import threading
import sys
import os
import argparse

# Add project root to path so we can import feishu_kit
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import lark_oapi as lark
from lark_oapi.ws import Client as WSClient

# 复用 feishu_kit 的组件
from feishu_kit.client import FeishuClient
from feishu_kit.components import (
    Card, Div, Text, Image, Button, SelectStatic, Option, Markdown,
    ColumnSet, Column, Form, Input, DatePicker, InteractiveContainer, HR
)

# ================= 配置区域 =================
APP_ID = os.getenv("FEISHU_APP_ID", "cli_xxxxxx")
APP_SECRET = os.getenv("FEISHU_APP_SECRET", "secret_xxxxxx")
DEFAULT_RECEIVE_ID = os.getenv("FEISHU_RECEIVE_ID") or os.getenv("FEISHU_OPEN_ID", "ou_xxxxxx")
DEFAULT_RECEIVE_ID_TYPE = os.getenv("FEISHU_RECEIVE_ID_TYPE", "open_id")

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("FeishuBot")

# ================= 1. 构建卡片 (复用 send_task.py 的逻辑) =================
def create_report_card():
    # 1. Create Card with Header
    card = Card(title="项目周报汇报 - Integrated", title_template="blue")
    
    # 2. Add Key Metrics
    col1_elements = [
        Markdown("**本周完成任务**\n<font color='green'>12</font>"),
        Markdown("**进行中**\n<font color='blue'>5</font>")
    ]
    col2_elements = [
        Markdown("**潜在风险**\n<font color='red'>1</font>"),
        Markdown("**需协助**\n<font color='grey'>0</font>")
    ]
    columns = [
        Column(elements=col1_elements, width="weighted", weight=1),
        Column(elements=col2_elements, width="weighted", weight=1)
    ]
    
    card.add_element(Div("关键指标概览"))
    card.add_element(ColumnSet(columns))
    card.add_element(HR())

    # 3. Add Form
    form_elements = []
    
    # 3.1 Date Picker
    form_elements.append(Div("汇报日期"))
    form_elements.append(DatePicker(name="report_date", placeholder="请选择日期"))
    
    # 3. Add Form
    form_elements = []
    
    # 3.1 Date Picker
    form_elements.append(Div("汇报日期"))
    form_elements.append(DatePicker(name="report_date", placeholder="请选择日期"))
    
    # 3.2 Inputs
    form_elements.append(Div("本周工作总结"))
    form_elements.append(Input(name="summary", placeholder="请输入本周主要产出..."))
    
    form_elements.append(Div("下周工作计划"))
    form_elements.append(Input(name="plan", placeholder="请输入下周计划..."))
    
    # 3.3 Select
    phase_options = [
        Option("需求分析", "analysis"),
        Option("开发阶段", "dev"),
        Option("测试阶段", "test"),
        Option("上线部署", "deploy")
    ]
    form_elements.append(Div("当前项目阶段"))
    form_elements.append(SelectStatic(name="phase", placeholder="选择阶段", options=phase_options))
    
    # 4. Interactive Actions
    # 提交按钮：action_type="form_submit", 必须设置 name
    btn_submit = Button("提交周报", type="primary", value={"action": "submit_report"}, action_type="form_submit", name="btn_submit")
    
    # 存草稿按钮：同样触发提交以便获取表单数据，但业务逻辑不同
    btn_save = Button("存草稿", type="default", value={"action": "save_draft"}, action_type="form_submit", name="btn_save")
    
    # 使用 InteractiveContainer 包裹两个按钮，实现水平排列
    form_elements.append(InteractiveContainer(elements=[btn_submit, btn_save]))
    
    card.add_element(Form(name="weekly_report_form", elements=form_elements))
    
    return card

# ================= 2. 发送卡片功能 =================
def send_initial_card(receive_id_type: str, receive_id: str):
    logger.info("正在发送初始卡片...")
    try:
        # 使用 feishu_kit 发送 (基于 requests)
        client = FeishuClient(APP_ID, APP_SECRET)
        card = create_report_card()
        
        resp = client.send_card(receive_id_type, receive_id, card)
        
        if resp.get("code") == 0:
            logger.info(f"卡片发送成功! Message ID: {resp.get('data', {}).get('message_id')}")
        else:
            logger.error(f"卡片发送失败: {resp}")
            
    except Exception as e:
        logger.error(f"发送异常: {e}")

# ================= 3. WebSocket 事件处理 =================
def do_interactive_card(data):
    """
    处理卡片交互事件
    """
    event = data.event
    operator_id = event.operator.open_id
    action_value = event.action.value
    action_tag = event.action.tag
    
    # 获取表单数据
    form_values = event.action.form_value or {}
    
    logger.info(f"[收到交互] 用户: {operator_id}, 动作: {action_tag}, Value: {action_value}")
    
    if form_values:
        logger.info(f"[表单数据] {json.dumps(form_values, ensure_ascii=False)}")
    
    action_key = action_value.get("action") if action_value else None
    
    # 业务逻辑与响应
    try:
        if action_key == "submit_report":
            # 简单校验
            summary = form_values.get("summary")
            if not summary:
                logger.warning("校验失败: summary为空")
                return {"toast": {"type": "error", "content": "请填写本周工作总结！"}}
                
            logger.info("校验通过，返回成功Toast")
            return {
                "toast": {
                    "type": "success",
                    "content": "周报提交成功！(Integrated Bot)"
                }
            }
            
        elif action_key == "save_draft":
            logger.info("保存草稿，返回成功Toast")
            return {
                "toast": {
                    "type": "info",
                    "content": "草稿已保存"
                }
            }
        
        logger.info("默认响应")
        return {"toast": {"type": "success", "content": "操作成功"}}
        
    except Exception as e:
        logger.error(f"处理交互异常: {e}", exc_info=True)
        return {"toast": {"type": "error", "content": "系统繁忙"}}

def do_message_read(data):
    pass  # 忽略已读事件，避免报错

# ================= 4. 主程序入口 =================
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--receive-id-type", default=DEFAULT_RECEIVE_ID_TYPE)
    parser.add_argument("--receive-id", default=DEFAULT_RECEIVE_ID)
    args = parser.parse_args()

    if APP_ID == "cli_xxxxxx" or APP_SECRET == "secret_xxxxxx":
        logger.error("请设置环境变量 FEISHU_APP_ID, FEISHU_APP_SECRET")
        return
    if args.receive_id == "ou_xxxxxx":
        logger.error("请通过环境变量 FEISHU_RECEIVE_ID(或 FEISHU_OPEN_ID) 或命令行参数 --receive-id 传入接收者")
        return

    # 1. 配置 WebSocket 事件处理器
    event_handler = lark.EventDispatcherHandler.builder("", "") \
        .register_p2_card_action_trigger(do_interactive_card) \
        .register_p2_im_message_message_read_v1(do_message_read) \
        .build()

    # 2. 初始化 WebSocket 客户端
    ws_client = WSClient(
        APP_ID, 
        APP_SECRET, 
        event_handler=event_handler, 
        log_level=lark.LogLevel.INFO
    )

    # 3. 在独立线程中启动 WebSocket 监听
    # 这样主线程可以继续执行发送任务，或者响应 Ctrl+C 退出
    ws_thread = threading.Thread(target=ws_client.start)
    ws_thread.daemon = True # 设置为守护线程，主程序退出时自动结束
    ws_thread.start()
    
    logger.info("WebSocket 服务启动中...")
    
    # 等待连接建立 (简单延时，实际可优化为等待连接成功信号)
    time.sleep(3)
    
    # 4. 发送一张新卡片进行测试
    send_initial_card(args.receive_id_type, args.receive_id)

    # 5. 保持主线程运行，直到用户按 Ctrl+C
    logger.info("服务运行中，按 Ctrl+C 退出...")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("正在停止服务...")

if __name__ == "__main__":
    main()
