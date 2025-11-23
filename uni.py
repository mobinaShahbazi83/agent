# app.py
"""
Flask Web App برای چت‌بات قوانین آموزشی دانشگاه
"""

from flask import Flask, render_template, request, jsonify, session
from codewords_client import AsyncCodewordsClient
import asyncio
import os
import uuid
from datetime import datetime

app = Flask(__name__)
app.secret_key = "your-secret-key-change-this"  # برای session management

# تنظیم CodeWords API Key
os.environ["CODEWORDS_API_KEY"] = "cwk-6fc38fb4dae24cb280b863ec32328a9eaa9b1ffcbe3b7840cb9015750ae75cb3"

async def call_chatbot(question: str, session_id: str):
    """فراخوانی چت‌بات CodeWords"""
    async with AsyncCodewordsClient() as client:
        response = await client.run(
            service_id="university_rules_chatbot_67dc1e98",
            inputs={
                "question": question,
                "session_id": session_id
            }
        )
        return response.json()

@app.route('/')
def index():
    """صفحه اصلی"""
    # ساخت session_id منحصر به فرد برای هر کاربر
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
    
    return render_template('chat.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    """API endpoint برای ارسال سوال"""
    try:
        data = request.get_json()
        question = data.get('question', '').strip()
        
        if not question:
            return jsonify({"error": "سوال نمی‌تواند خالی باشد"}), 400
        
        # دریافت session_id
        session_id = session.get('session_id', 'default')
        
        # فراخوانی چت‌بات
        result = asyncio.run(call_chatbot(question, session_id))
        
        return jsonify({
            "answer": result["answer"],
            "timestamp": datetime.now().strftime("%H:%M")
        })
    
    except Exception as e:
        return jsonify({"error": f"خطا در دریافت پاسخ: {str(e)}"}), 500

@app.route('/api/new-session', methods=['POST'])
def new_session():
    """شروع session جدید"""
    session['session_id'] = str(uuid.uuid4())
    return jsonify({"message": "مکالمه جدید شروع شد", "session_id": session['session_id']})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)