import json

import requests

from shared.agent.config import load_environment, require_env
from shared.agent.prompt import SYSTEM_PROMPT
from shared.agent.tools import TOOLS, dispatch_tool


def _build_client() -> tuple[str, str, str]:
    """Load the Azure OpenAI endpoint, model name, and API key from environment."""
    load_environment()
    endpoint = require_env("AZURE_AI_FOUNDRY_PROJECT_ENDPOINT").rstrip("/")
    model = require_env("AZURE_AI_FOUNDRY_MODEL")
    api_key = require_env("AZURE_AI_FOUNDRY_API_KEY")
    return endpoint, model, api_key


def _create_chat_completion(endpoint: str, model: str, api_key: str, messages: list[dict]) -> dict:
    """Send one chat-completions request with tool metadata to the Azure model."""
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
    """Run the conversation loop until the model returns a final answer.

    The model can either respond directly or request one or more tools. When a
    tool is requested, this function executes it, appends the tool result back
    into the conversation, and asks the model again.
    """
    endpoint, model, api_key = _build_client()
    conversation = [{"role": "system", "content": SYSTEM_PROMPT}, *messages]
    tool_events: list[dict] = []

    # Guard against endless tool loops by capping the number of model turns.
    for _ in range(6):
        response = _create_chat_completion(endpoint, model, api_key, conversation)
        message = response["choices"][0]["message"]
        tool_calls = message.get("tool_calls") or []

        if tool_calls:
            # Preserve the assistant's tool request so the next model turn sees
            # both the tool call and the tool result in the conversation.
            assistant_message = {
                "role": "assistant",
                "content": message.get("content") or "",
                "tool_calls": tool_calls,
            }
            conversation.append(assistant_message)

            for tool_call in tool_calls:
                function_data = tool_call["function"]
                arguments = json.loads(function_data.get("arguments") or "{}")

                # Execute the requested tool locally, then feed the raw result
                # back to the model as a tool message.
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

            # Ask the model again now that the requested tool results are present.
            continue

        # No tool call means the model has produced a final user-facing answer.
        return message.get("content") or "", tool_events

    return "I could not complete the request after several tool calls.", tool_events