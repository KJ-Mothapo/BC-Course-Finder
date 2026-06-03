from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import json
import os

app = Flask(__name__)
CORS(app)

API_KEY = "AIzaSyC7NeAO2234M8pFqCmlRYEXN2Clsa3ZKqY"

chat_memory = []

DATA_FILE = "data.json"

def load_data():
    if not os.path.exists(DATA_FILE):
        return {"messages": [], "stats": {"total_questions": 0, "common_topics": {}}}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

knowledge_base = {
    "software developer": "Builds applications and systems.",
    "data scientist": "Analyzes data for insights.",
    "network engineer": "Manages networks."
}

def rule_engine(msg):
    msg = msg.lower()

    if "diploma" in msg and "degree" in msg:
        return "Diploma (3 years) vs Degree (4 years with deeper theory)."

    if "math" in msg:
        return "Maths is required for most IT fields. Maths Literacy limits options."

    if "career" in msg:
        return "Software Developer, Data Scientist, Network Engineer."

    for key in knowledge_base:
        if key in msg:
            return knowledge_base[key]

    return None

def ask_ai(message, context):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={API_KEY}"

    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": f"You are BC CourseFinder AI.\nConversation:\n{context}\nUser: {message}"
                    }
                ]
            }
        ]
    }

    res = requests.post(url, json=payload)
    data = res.json()

    try:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except:
        return "AI error."

@app.route("/ask", methods=["POST"])
def ask():
    user_message = request.json.get("message")

    # Memory
    chat_memory.append(f"User: {user_message}")
    if len(chat_memory) > 5:
        chat_memory.pop(0)

    context = "\n".join(chat_memory)

    # Analytics
    data = load_data()
    data["messages"].append(user_message)
    data["stats"]["total_questions"] += 1
    save_data(data)

    # Rules first
    rule = rule_engine(user_message)
    if rule:
        return jsonify({"reply": rule})

    # AI fallback
    reply = ask_ai(user_message, context)
    return jsonify({"reply": reply})

@app.route("/admin", methods=["GET"])
def admin():
    return jsonify(load_data())

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
