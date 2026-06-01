import os
import json
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
import openai
from datetime import datetime
import logging

load_dotenv()

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configure OpenAI
api_key = os.getenv("OPENAI_API_KEY")
if api_key:
    openai.api_key = api_key

def load_resume_data():
    """Load resume from JSON file"""
    try:
        with open('resume.json', 'r') as f:
            return json.dumps(json.load(f), indent=2)
    except FileNotFoundError:
        logger.warning("resume.json not found, using default data")
        return json.dumps({
            "name": "Albin Biju",
            "title": "Python Developer & AI Enthusiast",
            "status": "AI Assistant"
        })

resume_context = load_resume_data()
chat_history = []
max_history = 15

def get_ai_response(user_query, history_text):
    """Get response from OpenAI API"""
    try:
        if not api_key:
            return "Error: API key not configured"
        
        prompt = f"""You are Albin's AI alter ego - a witty, intelligent, and sophisticated assistant.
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

        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are Albin's AI assistant, professional and witty."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        return response.choices[0].message.content.strip()
    
    except openai.error.AuthenticationError:
        logger.error("Invalid API key")
        return "Error: Invalid API key. Please check your OPENAI_API_KEY."
    except openai.error.RateLimitError:
        logger.error("Rate limit exceeded")
        return "Error: API rate limit exceeded. Please try again later."
    except openai.error.APIError as e:
        logger.error(f"OpenAI API error: {str(e)}")
        return f"Error: {str(e)}"
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return f"Error: {str(e)}"

@app.route('/')
def home():
    """Render main page"""
    return render_template('main.html')

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    api_configured = bool(api_key)
    return jsonify({
        "status": "active",
        "timestamp": datetime.now().isoformat(),
        "api_key_configured": api_configured,
        "chat_history_count": len(chat_history)
    }), 200

@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat messages"""
    global chat_history
    
    try:
        # Get user message
        data = request.get_json()
        if not data:
            return jsonify({"error": "No JSON data provided", "success": False}), 400
        
        user_query = data.get("message", "").strip()
        
        # Validate message
        if not user_query:
            return jsonify({"error": "Empty message", "success": False}), 400
        
        if len(user_query) > 500:
            return jsonify({"error": "Message too long (max 500 characters)", "success": False}), 400
        
        logger.info(f"Received message: {user_query[:50]}...")
        
        # Build history context
        history_text = "\n".join(chat_history[-10:]) if chat_history else ""
        
        # Get AI response
        bot_reply = get_ai_response(user_query, history_text)
        
        # Update history
        chat_history.append(f"User: {user_query}")
        chat_history.append(f"AI: {bot_reply}")
        
        # Keep history size manageable
        if len(chat_history) > max_history:
            chat_history = chat_history[-max_history:]
        
        logger.info("Chat processed successfully")
        
        return jsonify({
            "response": bot_reply,
            "timestamp": datetime.now().isoformat(),
            "success": True
        }), 200
    
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Chat error: {error_msg}")
        logger.exception("Full traceback:")
        
        return jsonify({
            "error": "Failed to process message",
            "details": error_msg,
            "success": False
        }), 500

@app.route('/chat/history', methods=['GET'])
def get_history():
    """Get chat history"""
    try:
        return jsonify({
            "history": chat_history,
            "count": len(chat_history),
            "success": True
        }), 200
    except Exception as e:
        logger.error(f"History error: {str(e)}")
        return jsonify({"error": str(e), "success": False}), 500

@app.route('/chat/clear', methods=['POST'])
def clear_history():
    """Clear chat history"""
    global chat_history
    try:
        chat_history = []
        logger.info("Chat history cleared")
        return jsonify({
            "message": "Chat history cleared",
            "success": True
        }), 200
    except Exception as e:
        logger.error(f"Clear history error: {str(e)}")
        return jsonify({"error": str(e), "success": False}), 500

@app.errorhandler(404)
def not_found(e):
    """Handle 404 errors"""
    return jsonify({
        "error": "Endpoint not found",
        "success": False
    }), 404

@app.errorhandler(500)
def server_error(e):
    """Handle 500 errors"""
    return jsonify({
        "error": "Server error",
        "details": str(e),
        "success": False
    }), 500

if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("🤖 ALBIN AI CHATBOT SERVER")
    print("=" * 60)
    print(f"✓ OpenAI API Key: {'Configured' if api_key else '❌ NOT CONFIGURED'}")
    print(f"✓ Resume Data: Loaded")
    print(f"✓ Chat History: Initialized")
    print("=" * 60)
    print("🚀 Starting server on http://localhost:5000")
    print("📝 Open browser and navigate to http://localhost:5000")
    print("=" * 60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
