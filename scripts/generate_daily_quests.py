import os
import json
import urllib.request
import urllib.error
from datetime import datetime

API_KEY = str(os.environ.get("GEMINI_API_KEY", "")).strip()

CAREER_DOMAINS = [
    {"id": 1, "name": "Medical & Health-Tech"},
    {"id": 2, "name": "Automobiles, EV, Robotics & Space"},
    {"id": 3, "name": "AI, Cloud, Cybersecurity & Microchips"},
    {"id": 4, "name": "Art, 3D Gaming, UI/UX & VFX"},
    {"id": 5, "name": "FinTech, E-Commerce & Digital Marketing"},
    {"id": 6, "name": "Green Energy, Sustainability & Cyber Law"},
    {"id": 7, "name": "Aviation, Commercial Pilot & Marine Tech"},
    {"id": 8, "name": "Railways, Metro, Fleet Management & Smart Traffic"},
    {"id": 9, "name": "3D Construction, Architecture & Smart Cities"},
    {"id": 10, "name": "EdTech, Cyber Psychology & OTT Media"},
    {"id": 11, "name": "E-Sports & Sports Biomechanics"},
    {"id": 12, "name": "Smart Electrical, Solar & Modern Auto Repair"},
    {"id": 13, "name": "Indian Army, Navy, Air Force, Fire Brigade & Police"},
    {"id": 14, "name": "Hydroponics, Drone Farming & Vet-Tech"},
    {"id": 15, "name": "Fashion Design, Makeup, Hair Styling & Fitness"},
    {"id": 16, "name": "Chef, Cloud Kitchen, Food Technology & Cinema"}
]

def call_gemini(prompt):
    models = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"]
    host = "generativelanguage" + ".googleapis.com"
    payload = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"}
    }).encode("utf-8")

    last_err = None
    for model in models:
        url = f"https://{host}/v1beta/models/{model}:generateContent?key={API_KEY}"
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as response:
                result = json.loads(response.read().decode("utf-8"))
                return result["candidates"][0]["content"]["parts"][0]["text"]
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="ignore")
            print(f"Model {model} failed with {e.code}: {err_body}")
            last_err = e
    raise last_err

def generate_all_quests():
    prompt = f"""
    You are a real-world business & career mentor creating a daily 1-minute suspense scenario challenge for Indian students.
    Generate 1 practical, high-stakes real-world business/workplace scenario question for EACH of these 16 career domains:
    {json.dumps(CAREER_DOMAINS)}

    Return ONLY valid JSON (no markdown, no backticks) as a dictionary where keys are domain IDs ("1" to "16") and values follow this exact structure:
    {{
      "1": {{
        "q_mr": "Suspense real-world scenario question in simple Marathi (2-3 lines)",
        "q_en": "Suspense real-world scenario question in simple English (2-3 lines)",
        "opt_mr": ["Option A Marathi", "Option B Marathi", "Option C Marathi", "Option D Marathi"],
        "opt_en": ["Option A English", "Option B English", "Option C English", "Option D English"],
        "ans": 1,
        "hack_mr": "Secret Insider Industry Hack in Marathi (1-2 lines)",
        "hack_en": "Secret Insider Industry Hack in English (1-2 lines)",
        "teaser_mr": "Cliffhanger suspense teaser for tomorrow's challenge in Marathi (1 line)",
        "teaser_en": "Cliffhanger suspense teaser for tomorrow's challenge in English (1 line)"
      }}
    }}
    """

    text_output = call_gemini(prompt)
    quests_data = json.loads(text_output)

    final_output = {
        "updated_date": datetime.utcnow().strftime("%Y-%m-%d"),
        "quests": quests_data
    }

    os.makedirs("data", exist_ok=True)
    with open("data/daily_quests.json", "w", encoding="utf-8") as f:
        json.dump(final_output, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    generate_all_quests()
