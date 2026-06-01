# 🤖 Albin AI Chatbot - Setup Instructions

## 📋 Prerequisites
- Python 3.8 or higher
- OpenAI API Key
- pip (Python package manager)

## 🔧 Setup Steps

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

Or manually install:
```bash
pip install Flask==2.3.3 python-dotenv==1.0.0 openai==0.27.8 requests==2.31.0
```

### Step 2: Configure Environment
Make sure your `.env` file has:
```
OPENAI_API_KEY=your_api_key_here
```

### Step 3: Run the Application
```bash
python app_new.py
```

You should see:
```
============================================================
🤖 ALBIN AI CHATBOT SERVER
============================================================
✓ OpenAI API Key: Configured
✓ Resume Data: Loaded
✓ Chat History: Initialized
============================================================
🚀 Starting server on http://localhost:5000
📝 Open browser and navigate to http://localhost:5000
============================================================
```

### Step 4: Open Browser
Navigate to: **http://localhost:5000**

## 🎯 Features

✨ **3D Futuristic UI**
- Animated cosmic background with twinkling stars
- Floating orbs and gradient effects
- Smooth message animations
- Loading indicators

💬 **Smart Chat**
- Context-aware responses using OpenAI
- Conversation history management
- Real-time message display

🎨 **Interactive Controls**
- Clear chat history
- Dark mode toggle
- Character counter
- Status indicator

## 🔍 Troubleshooting

### Error: "Oops! Something went wrong"

**Solution 1: Check API Key**
- Verify OPENAI_API_KEY is in .env file
- Make sure key is valid and has credits

**Solution 2: Check Dependencies**
```bash
pip install -r requirements.txt --upgrade
```

**Solution 3: View Server Logs**
Look at the Flask console output for detailed error messages

### Error: "ModuleNotFoundError"
Run:
```bash
pip install -r requirements.txt
```

### Error: "Connection refused"
- Make sure Flask server is running
- Check if port 5000 is not being used by another app
- Try different port by editing the last line in app_new.py:
  ```python
  app.run(debug=True, host='0.0.0.0', port=5001)
  ```

## 📁 File Structure
```
datasciencecnn/
├── app_new.py              (Main Flask app - use this!)
├── templates/
│   └── main.html           (Frontend UI)
├── static/
│   └── style3.css          (Styling)
├── resume.json             (Your resume data)
├── .env                    (API key - keep private!)
└── requirements.txt        (Dependencies)
```

## 🚀 Deployment Tips

To run on a different port:
```bash
python app_new.py  # Then access http://localhost:5000
```

To disable debug mode (production):
Edit the last line in app_new.py:
```python
app.run(debug=False, host='0.0.0.0', port=5000)
```

## 📞 Support

If you encounter issues:
1. Check the Flask console for error messages
2. Verify your API key is valid
3. Ensure all dependencies are installed
4. Try clearing browser cache (Ctrl+Shift+Delete)

Enjoy your AI chatbot! 🎉
