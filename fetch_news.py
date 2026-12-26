import json, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone

BASE = "".join(["https://", "news.google.", "com/rss/search?q="])

PATHS = {
    "medical_healthtech": "Medical+HealthTech+Hospital+India",
    "auto_robotics_space": "Electric+Vehicle+Robotics+ISRO+Space+India",
    "ai_cloud_cyber": "Artificial+Intelligence+Cloud+Cybersecurity+Semiconductor",
    "art_gaming_design": "Gaming+VFX+UI+UX+Design+India",
    "business_fintech": "FinTech+Ecommerce+Digital+Marketing+Startup+India",
    "env_sustainability_law": "Green+Energy+Sustainability+Cyber+Law+India",
    "aviation_marine": "Aviation+Commercial+Pilot+Marine+Tech+India",
    "transport_metro": "Indian+Railways+Metro+Smart+Traffic+Logistics",
    "construction_smartcity": "Smart+City+Architecture+3D+Construction+India",
    "edtech_psychology_media": "EdTech+OTT+Media+Psychology+India",
    "sports_esports": "Esports+Sports+Tech+India",
    "skill_solar_ev": "Solar+Energy+EV+Repair+Skill+India",
    "defence_emergency": "Indian+Army+Navy+Air+Force+Defence+Tech",
    "agritech_vet": "AgriTech+Drone+Farming+Hydroponics+India",
    "fashion_fitness": "Fashion+Design+Fitness+Wellness+India",
    "foodtech_culinary": "Food+Tech+Cloud+Kitchen+Nutrition+India"
}

LANG_PARAMS = {
    "mr": "&hl=mr&gl=IN&ceid=IN:mr",
    "hi": "&hl=hi&gl=IN&ceid=IN:hi",
    "en": "&hl=en-IN&gl=IN&ceid=IN:en"
}

BLOCKLIST = ["betting", "gambling", "casino", "numerology", "rummy", "lottery", "scam", "जुगार", "सट्टा"]

result = {
    "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    "paths": {}
}

has_news = False

for path_key, query in PATHS.items():
    result["paths"][path_key] = {"mr": [], "hi": [], "en": []}
    for lang, param in LANG_PARAMS.items():
        url = BASE + query + param
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            xml_data = urllib.request.urlopen(req, timeout=15).read()
            root = ET.fromstring(xml_data)
            for item in root.findall(".//item"):
                title = item.findtext("title", "")
                link = item.findtext("link", "")
                source = item.findtext("source", "Google News")
                if any(bad in title.lower() for bad in BLOCKLIST):
                    continue
                result["paths"][path_key][lang].append({
                    "title": title,
                    "link": link,
                    "source": source
                })
                has_news = True
                if len(result["paths"][path_key][lang]) >= 5:
                    break
        except Exception:
            pass

if has_news:
    with open("data/news.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
