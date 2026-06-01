import os
import json
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from datetime import datetime
import logging
import traceback

load_dotenv()

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_resume_data():
    """Load resume from resume.json next to this file (robust to CWD)."""
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        resume_path = os.path.join(base_dir, "resume.json")
        with open(resume_path, "r", encoding="utf-8") as f:
            return json.dumps(json.load(f), indent=2)
    except FileNotFoundError:
        logger.warning("resume.json not found; using default resume context")
        return json.dumps({"name": "Albin", "status": "AI Assistant"})


resume_context = load_resume_data()

# NOTE: Global chat history is kept as in the original project.
# If you need per-user chat history, switch to session-based storage.
chat_history = []
max_history = 15

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    logger.error("OPENAI_API_KEY is missing! Check your .env file.")

# Instantiate the client only if API key exists; otherwise fail gracefully on /chat
llm = None
if api_key:
    # Groq frequently deprecates models; keep a default that is usually supported.
    # Override with GROQ_MODEL in your .env if needed.
    llm = ChatOpenAI(
        model=os.getenv("GROQ_MODEL", "llama-3.1-8b-instant"),
        openai_api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
    )


@app.route("/")
def home():
    return render_template("main.html")


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "active", "timestamp": datetime.now().isoformat()})


@app.route("/chat", methods=["POST"])
def chat():
    global chat_history
    try:
        if llm is None:
            return jsonify({"error": "OPENAI_API_KEY is not configured", "success": False}), 503

        data = request.get_json()
        if not data:
            return jsonify({"error": "Invalid JSON format", "success": False}), 400

        user_query = data.get("message", "").strip()
        if not user_query:
            return jsonify({"error": "Empty message", "success": False}), 400

        history_text = "\n".join(chat_history[-10:]) if chat_history else ""

        prompt = f"""
You are Albin's AI alter ego - a witty, intelligent, and sophisticated assistant.
Be conversational, engaging, and occasionally use humor.

GUIDELINES:
- Be professional yet personable
- Use "haha" or "lol" sparingly for emphasis
- Reference previous conversation context when relevant
- Keep responses concise (2-3 sentences typically)
- Be helpful and knowledgeable

RESUME CONTEXT:
{resume_context}

CONVERSATION HISTORY:
{history_text}

USER: {user_query}

Respond naturally as Albin's AI:"""

        response = llm.invoke(prompt)
        bot_reply = response.content

        chat_history.append(f"User: {user_query}")
        chat_history.append(f"AI: {bot_reply}")

        if len(chat_history) > max_history:
            chat_history = chat_history[-max_history:]

        return jsonify({"response": bot_reply, "timestamp": datetime.now().isoformat(), "success": True})

    except Exception as e:
        logger.error(f"Chat error ({type(e).__name__}): {str(e)}\n{traceback.format_exc()}")
        return jsonify(
            {
                "error": "Failed to process message",
                "details": "The AI service returned an unexpected response. Please check your API configuration.",
                "success": False,
            }
        ), 500


@app.route("/chat/history", methods=["GET"])
def get_history():
    return jsonify({"history": chat_history, "count": len(chat_history), "success": True})


@app.route("/chat/clear", methods=["POST"])
def clear_history():
    global chat_history
    chat_history = []
    return jsonify({"message": "Chat history cleared", "success": True})


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)

