import json
import os
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

# 1. तुमच्या अ‍ॅपमधील मूळ 16 कॅटेगरी IDs आणि त्यांचे अचूक कीवर्ड्स
PATHS = {
    "medical_healthtech": "HealthTech OR medical technology OR operation theatre hospital career India",
    "auto_robotics_space": "Electric vehicle OR robotics OR ISRO space tech India",
    "ai_cloud_cyber": "Artificial Intelligence OR Cloud Computing OR cybersecurity microchips India",
    "art_gaming_design": "Game development OR VFX OR UI UX design AVGC India",
    "business_fintech": "FinTech startup OR E-commerce OR digital marketing jobs India",
    "env_sustainability_law": "Renewable energy OR sustainability OR cyber law India",
    "aviation_marine": "Aviation pilot OR aerospace OR marine technology India",
    "transport_metro": "Indian Railways OR Metro rail OR smart traffic logistics India",
    "construction_smartcity": "Smart city project OR 3D construction OR architecture India",
    "edtech_psychology_media": "EdTech OR OTT media industry OR cyber psychology digital education India",
    "sports_esports": "Esports tournament OR sports biomechanics technology India",
    "skill_solar_ev": "Solar technician OR EV auto repair OR smart electrical vocational India",
    "defence_emergency": "Indian Army Navy Air Force OR fire brigade police DRDO India",
    "agritech_vet": "Drone farming OR hydroponics OR AgriTech veterinary India",
    "fashion_fitness": "Fashion design OR makeup hair styling fitness wellness India",
    "foodtech_culinary": "Food technology OR cloud kitchen OR chef culinary nutrition India"
}

# 2. अनावश्यक बातम्या रोखण्यासाठी Blocklist
BLOCKED_WORDS = [
    "cricket", "ipl", "bollywood", "actor", "actress", "murder", 
    "accident", "instagram.com", "rashi", "horoscope", "match prediction", "tv9"
]

RSS_BASE = "".join(["https://", "news.google.", "com/rss/search?q="])
TRANS_BASE = "".join(["https://", "translate.googleapis.", "com/translate_a/single?client=gtx&sl=en&dt=t"])

def translate_text(text, target_lang):
    try:
        encoded = urllib.parse.quote(text)
        url = f"{TRANS_BASE}&tl={target_lang}&q={encoded}"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as res:
            data = json.loads(res.read().decode('utf-8'))
            return "".join([part[0] for part in data[0] if part[0]])
    except Exception:
        return text

def fetch_english_news(query):
    encoded_query = urllib.parse.quote(query)
    url = f"{RSS_BASE}{encoded_query}&hl=en-IN&gl=IN&ceid=IN:en"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    articles = []
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            xml_data = response.read()
            root = ET.fromstring(xml_data)
            for item in root.findall('.//item'):
                title = item.find('title').text if item.find('title') is not None else ""
                link = item.find('link').text if item.find('link') is not None else ""
                source_el = item.find('source')
                source = source_el.text if source_el is not None else "Tech News"

                lower_title = title.lower()
                if any(bad_word in lower_title for bad_word in BLOCKED_WORDS):
                    continue

                articles.append({
                    "title_en": title,
                    "link": link,
                    "source": source
                })
                if len(articles) >= 2:
                    break
    except Exception as e:
        print(f"Error fetching {query}: {e}")
    return articles

def build_article(title, category, link, source):
    return {
        "title": title,
        "headline": title,
        "category": category,
        "tag": category,
        "link": link,
        "url": link,
        "source": source,
        "date": datetime.now(timezone.utc).strftime("%d %b %Y")
    }

def main():
    en_list, mr_list, hi_list = [], [], []
    
    for category, query in PATHS.items():
        items = fetch_english_news(query)
        for item in items:
            en_title = item["title_en"]
            mr_title = translate_text(en_title, 'mr')
            hi_title = translate_text(en_title, 'hi')
            
            en_list.append(build_article(en_title, category, item["link"], item["source"]))
            mr_list.append(build_article(mr_title, category, item["link"], item["source"]))
            hi_list.append(build_article(hi_title, category, item["link"], item["source"]))

    if len(en_list) > 0:
        os.makedirs("data", exist_ok=True)
        output = {
            "last_updated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            "en": en_list,
            "mr": mr_list,
            "hi": hi_list,
            "english": en_list,
            "marathi": mr_list,
            "hindi": hi_list,
            "news": {
                "en": en_list,
                "mr": mr_list,
                "hi": hi_list
            }
        }
        with open("data/news.json", "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
        print(f"Successfully updated {len(en_list)} articles in all 3 languages!")

if __name__ == "__main__":
    main()
