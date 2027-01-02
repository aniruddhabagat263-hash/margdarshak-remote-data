import os
import json
import datetime
import urllib.request

API_KEY = os.environ.get("GEMINI_API_KEY")
URL = f"https://googleapis.com{API_KEY}"

today = datetime.date.today().isoformat()

prompt = f"""
Generate 2 fresh, practical multiple-choice technical quiz questions for each of these career domains:
networking, cybersecurity, cloud, ai_ml, web_dev, mobile_dev, data_science, digital_marketing, ui_ux, devops, blockchain, game_dev, iot, software_testing, business_analyst, it_support.

Date: {today}.
Return ONLY valid JSON without markdown formatting. Format:
{{
  "date": "{today}",
  "quizzes": {{
    "networking": [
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
