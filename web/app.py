from pathlib import Path
import sys

from flask import Flask, jsonify, render_template, request


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from shared.agent.client import chat_with_tools


app = Flask(__name__)


@app.get("/")
def index():
    return render_template("chat.html")


@app.post("/chat")
def chat():
    payload = request.get_json(silent=True) or {}
    messages = payload.get("messages", [])
    answer, tool_events = chat_with_tools(messages)
    return jsonify({"answer": answer, "tool_events": tool_events})


if __name__ == "__main__":
    app.run(debug=True, port=8000)