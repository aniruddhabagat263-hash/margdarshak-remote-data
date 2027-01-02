import os
import json
import datetime
import urllib.request

API_KEY = str(os.environ.get("GEMINI_API_KEY", "")).strip()
URL = "https" + "://generativelanguage." + "googleapis." + "com/v1beta/models/gemini-flash-latest:generateContent?key=" + API_KEY
today = datetime.date.today().isoformat()

prompt = f"""
Generate 2 fresh, practical multiple-choice quiz questions for each of these 16 career domain IDs (1 to 16):
1: Medical & Healthcare
2: Automobiles, EV & Robotics
3: AI, Cloud, Cybersecurity & IT
4: Art, 3D Gaming, UI/UX & Media
5: FinTech, E-Commerce & Business
6: Green Energy & Sustainability
7: Aviation & Commercial Drones
8: Railways, Metro & Logistics
9: 3D Construction & Smart Infrastructure
10: EdTech & Cyber Psychology
11: E-Sports & Sports Tech
12: Smart Electrical & IoT
13: Indian Army, Navy & Defense Tech
14: Hydroponics & AgriTech
15: Fashion Design & Smart Textiles
16: Chef, Cloud Kitchen & Food Tech

Date: {today}.
Return ONLY valid JSON without markdown formatting. Format:
{{
  "date": "{today}",
  "quizzes": {{
    "1": [
      {{
        "q_mr": "Marathi question",
        "q_en": "English question",
        "options_mr": ["A", "B", "C", "D"],
        "options_en": ["A", "B", "C", "D"],
        "answerIndex": 0,
        "tip_mr": "Short Marathi learning tip",
        "tip_en": "Short English learning tip"
      }}
    ]
  }}
}}
"""

data = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
req = urllib.request.Request(URL, data=data, headers={"Content-Type": "application/json"})

with urllib.request.urlopen(req) as resp:
    result = json.loads(resp.read().decode("utf-8"))
    raw_text = result["candidates"][0]["content"]["parts"][0]["text"]
    clean_json = raw_text.replace("```json", "").replace("```", "").strip()
    parsed = json.loads(clean_json)

os.makedirs("data", exist_ok=True)
with open("data/daily_quiz.json", "w", encoding="utf-8") as f:
    json.dump(parsed, f, ensure_ascii=False, indent=2)

print("Daily quiz updated successfully!")
