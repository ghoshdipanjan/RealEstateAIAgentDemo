import requests

from shared.agent.config import get_function_app_base_url


def fetch_listings() -> dict:
    response = requests.get(f"{get_function_app_base_url()}/listings", timeout=20)
    response.raise_for_status()
    return response.json()


def calculate_mortgage(payload: dict) -> dict:
    response = requests.post(
        f"{get_function_app_base_url()}/mortgage",
        json=payload,
        timeout=20,
    )

    if response.ok:
        return response.json()

    try:
        error_payload = response.json()
    except ValueError:
        error_payload = {"error": response.text}

    return {
        "error": error_payload.get("error", "Unknown mortgage API error."),
        "status_code": response.status_code,
    }


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "fetch_listings",
            "description": "Fetch all available Australian property listings for the demo.",
            "parameters": {"type": "object", "properties": {}, "required": []},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_mortgage",
            "description": "Calculate a mortgage estimate for a selected property or a custom home price.",
            "parameters": {
                "type": "object",
                "properties": {
                    "property_id": {"type": "string"},
                    "home_price": {"type": "number"},
                    "down_payment": {"type": "number"},
                    "annual_interest_rate": {"type": "number"},
                    "term_years": {"type": "integer"}
                }
            },
        },
    },
]


def dispatch_tool(tool_name: str, arguments: dict) -> dict:
    if tool_name == "fetch_listings":
        return fetch_listings()
    if tool_name == "calculate_mortgage":
        return calculate_mortgage(arguments)
    return {"error": f"Unsupported tool '{tool_name}'."}