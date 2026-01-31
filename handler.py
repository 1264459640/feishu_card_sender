import sys
import os
import json
import re

# Ensure the local directory is in path to find feishu_kit
sys.path.append(os.path.dirname(__file__))

try:
    from feishu_kit.client import FeishuClient
    from feishu_kit.components import Card, Markdown, Div, Button
except ImportError as e:
    print(json.dumps({"error": f"Import Error: {str(e)}"}))
    sys.exit(1)

def main():
    # 1. Get credentials from env
    app_id = os.environ.get("FEISHU_APP_ID")
    app_secret = os.environ.get("FEISHU_APP_SECRET")

    if not app_id or not app_secret:
        print(json.dumps({"error": "Environment variables FEISHU_APP_ID or FEISHU_APP_SECRET not set"}))
        sys.exit(1)

    # 2. Read input from stdin
    try:
        # Check if there is input
        if sys.stdin.isatty():
             # If run manually without input, just exit or print usage
             print(json.dumps({"error": "No input provided via stdin"}))
             sys.exit(1)
        
        input_data = json.load(sys.stdin)
    except Exception as e:
        print(json.dumps({"error": f"Failed to parse input JSON: {str(e)}"}))
        sys.exit(1)

    # 3. Parse parameters
    receive_id = input_data.get("receive_id")
    receive_id_type = input_data.get("receive_id_type", "open_id")
    
    # Priority: card_json > content
    card_json = input_data.get("card")
    
    # Legacy parameters
    title = input_data.get("title", "Message from Moltbot")
    content = input_data.get("content", "")

    if not receive_id:
        print(json.dumps({"error": "Missing required parameter: receive_id"}))
        sys.exit(1)
    
    card_to_send = None

    if card_json:
        # If card_json is provided (from Agent's script), use it directly
        card_to_send = card_json
    elif content:
        # Fallback to simple card construction
        card = Card(title=title, title_template="blue")
        
        # Add main content
        card.add_element(Markdown(content))
        
        # Optional: Extract URL and add a button
        # Regex to find http/https links
        urls = re.findall(r'(https?://[^\s\)]+)', content)
        if urls:
            first_url = urls[0]
            # Clean up trailing characters
            
            # Add a separator and button
            btn = Button("View Details", url=first_url, type="primary")
            card.add_element(Div(" ", extra=btn))
            
        card_to_send = card
    else:
        print(json.dumps({"error": "Missing required parameter: either 'card' (json object) or 'content' (string) must be provided"}))
        sys.exit(1)

    # 5. Send Message
    client = FeishuClient(app_id, app_secret)
    
    result = client.send_card(
        receive_id_type=receive_id_type,
        receive_id=receive_id,
        card=card_to_send
    )

    # 6. Output result
    print(json.dumps(result, ensure_ascii=False))

if __name__ == "__main__":
    main()
