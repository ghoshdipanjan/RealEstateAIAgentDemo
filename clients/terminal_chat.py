from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from shared.agent.client import chat_with_tools


def main() -> None:
    print("Real estate demo terminal chat. Type 'exit' to quit.")
    history: list[dict] = []

    while True:
        user_input = input("\nYou: ").strip()
        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit"}:
            break

        history.append({"role": "user", "content": user_input})
        answer, tool_events = chat_with_tools(history)
        history.append({"role": "assistant", "content": answer})

        if tool_events:
            print("\nTool activity:")
            for event in tool_events:
                print(f"- {event['tool']}({event['arguments']})")

        print(f"\nAssistant: {answer}")


if __name__ == "__main__":
    main()