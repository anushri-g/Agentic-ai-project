
import json
import requests
from uuid import uuid4


SERVER_URL = "http://127.0.0.1:8001"


def request_citation_verification(content, evidence):

    print("\n[A2A CLIENT] Discovering specialist...")

    card_response = requests.get(
        f"{SERVER_URL}/.well-known/agent-card.json",
        timeout=15
    )

    card_response.raise_for_status()
    agent_card = card_response.json()

    print("[A2A CLIENT] Connected to:", agent_card["name"])

    payload = {
        "content": content,
        "evidence": evidence
    }

    request_body = {
        "jsonrpc": "2.0",
        "id": str(uuid4()),
        "method": "SendMessage",
        "params": {
            "message": {
                "messageId": str(uuid4()),
                "role": "ROLE_USER",
                "parts": [
                    {
                        "text": json.dumps(payload)
                    }
                ]
            }
        }
    }

    print("[A2A CLIENT] Sending verification request...")

    response = requests.post(
    SERVER_URL,
    json=request_body,
    headers={
        "Content-Type": "application/json",
        "A2A-Version": "1.0"
    },
    timeout=180
)

    response.raise_for_status()

    result = response.json()

    if "error" in result:
        raise RuntimeError(result["error"])

    print("[A2A CLIENT] Response received!")

    return result["result"]
