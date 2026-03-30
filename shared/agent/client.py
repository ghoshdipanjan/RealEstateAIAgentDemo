import json

import requests

from shared.agent.config import load_environment, require_env
from shared.agent.prompt import SYSTEM_PROMPT
from shared.agent.tools import TOOLS, dispatch_tool


def _build_client() -> tuple[str, str, str]:
    load_environment()
    endpoint = require_env("AZURE_AI_FOUNDRY_PROJECT_ENDPOINT").rstrip("/")
    model = require_env("AZURE_AI_FOUNDRY_MODEL")
    api_key = require_env("AZURE_AI_FOUNDRY_API_KEY")
    return endpoint, model, api_key


def _create_chat_completion(endpoint: str, model: str, api_key: str, messages: list[dict]) -> dict:
    response = requests.post(
        f"{endpoint}/openai/v1/chat/completions",
        headers={
            "Content-Type": "application/json",
            "api-key": api_key,
            "Authorization": f"Bearer {api_key}",
        },
        json={
            "model": model,
            "messages": messages,
            "tools": TOOLS,
            "tool_choice": "auto",
        },
        timeout=60,
    )
    response.raise_for_status()
    return response.json()


def chat_with_tools(messages: list[dict]) -> tuple[str, list[dict]]:
    endpoint, model, api_key = _build_client()
    conversation = [{"role": "system", "content": SYSTEM_PROMPT}, *messages]
    tool_events: list[dict] = []

    for _ in range(6):
        response = _create_chat_completion(endpoint, model, api_key, conversation)
        message = response["choices"][0]["message"]
        tool_calls = message.get("tool_calls") or []

        if tool_calls:
            assistant_message = {
                "role": "assistant",
                "content": message.get("content") or "",
                "tool_calls": tool_calls,
            }
            conversation.append(assistant_message)

            for tool_call in tool_calls:
                function_data = tool_call["function"]
                arguments = json.loads(function_data.get("arguments") or "{}")
                result = dispatch_tool(function_data["name"], arguments)
                tool_events.append(
                    {
                        "tool": function_data["name"],
                        "arguments": arguments,
                        "result": result,
                    }
                )
                conversation.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call["id"],
                        "content": json.dumps(result),
                    }
                )

            continue

        return message.get("content") or "", tool_events

    return "I could not complete the request after several tool calls.", tool_events