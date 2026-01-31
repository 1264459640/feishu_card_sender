import sys
import os
import logging
import argparse

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from feishu_kit.client import FeishuClient
from feishu_kit.components import Card, Div, Markdown

# 配置日志
logging.basicConfig(level=logging.INFO)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--receive-id-type", default=os.getenv("FEISHU_RECEIVE_ID_TYPE", "open_id"))
    parser.add_argument("--receive-id", default=os.getenv("FEISHU_RECEIVE_ID") or os.getenv("FEISHU_OPEN_ID", "ou_xxxxxx"))
    args = parser.parse_args()

    # 请替换为真实的 App ID 和 App Secret
    APP_ID = os.getenv("FEISHU_APP_ID", "cli_xxxxxx")
    APP_SECRET = os.getenv("FEISHU_APP_SECRET", "secret_xxxxxx")
    
    RECEIVE_ID = args.receive_id
    RECEIVE_ID_TYPE = args.receive_id_type

    if APP_ID == "cli_xxxxxx":
        print("请设置环境变量 FEISHU_APP_ID, FEISHU_APP_SECRET")
        return
    if APP_SECRET == "secret_xxxxxx" or RECEIVE_ID == "ou_xxxxxx":
        print("请通过环境变量 FEISHU_APP_SECRET / FEISHU_RECEIVE_ID(或 FEISHU_OPEN_ID) 或命令行参数传入接收者")
        return

    client = FeishuClient(APP_ID, APP_SECRET)

    # 构建卡片
    card = Card(title="测试消息", title_template="blue")
    card.add_element(Div("这是一条通过 **FeishuKit** 发送的测试消息。"))
    card.add_element(Markdown("支持 *Markdown* 语法"))

    # 发送消息
    print(f"Sending message to {RECEIVE_ID}...")
    resp = client.send_card(receive_id_type=RECEIVE_ID_TYPE, receive_id=RECEIVE_ID, card=card)
    
    print("Response:")
    print(resp)

    if resp.get("code") == 0:
        print("发送成功!")
    else:
        print(f"发送失败: {resp.get('msg')}")

if __name__ == "__main__":
    main()
