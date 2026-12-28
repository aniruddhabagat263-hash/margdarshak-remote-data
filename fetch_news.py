import json
import os
import time
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

# 1. तुमच्या अ‍ॅपमधील (domainLabels) तंतोतंत 16 IDs आणि स्वच्छ कीवर्ड्स
PATHS = {
    "medical_healthtech": "HealthTech OR medical technology OR healthcare jobs India",
    "auto_robotics_space": "Electric vehicle OR robotics OR ISRO space tech India",
    "ai_cloud_cyber": "Artificial Intelligence OR Cloud Computing OR cybersecurity India",
    "art_gaming_design": "Game development OR VFX OR UI UX design India",
    "business_fintech": "FinTech startup OR E-commerce OR digital marketing jobs India",
    "env_sustainability_law": "Renewable energy OR sustainability OR cyber law India",
    "aviation_marine": "Aviation pilot OR aerospace OR marine technology India",
    "transport_metro": "Indian Railways OR Metro rail OR smart traffic India",
    "construction_smartcity": "Smart city project OR 3D construction OR architecture India",
    "edtech_psychology_media": "EdTech OR OTT media industry OR digital education India",
    "sports_esports": "Esports tournament OR sports technology India",
    "electrical_solar_auto": "Solar technician OR EV repair OR Skill India",
    "defence_security": "Indian Army Navy Air Force OR DRDO defence tech India",
    "agri_vet_tech": "Drone farming OR hydroponics OR AgriTech India",
    "fashion_design_tech": "Fashion technology OR beauty wellness fitness industry India",
    "food_tech_hospitality": "Food technology OR cloud kitchen OR hospitality India"
}

# 2. स्पॅम रोखण्यासाठी Blocklist
BLOCKED_WORDS = [
    "cricket", "ipl", "bollywood", "actor", "actress", "murder", 
    "accident", "instagram", "facebook", "youtube", "rashi", 
    "horoscope", "match prediction", "tv9", "#"
]

RSS_BASE = "https://news." + "google.com" + "/rss/search?q="

def translate_text(text, target_lang):
    encoded = urllib.parse.quote(text)
    # 1. प्राथमिक मोफत API (MyMemory - कधीही ब्लॉक होत नाही)
    try:
        m_host = "api.mymemory." + "translated.net"
        url1 = f"https://{m_host}/get?q={encoded}&langpair=en|{target_lang}"
        req1 = urllib.request.Request(url1, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req1, timeout=10) as res1:
            data1 = json.loads(res1.read().decode('utf-8'))
            translated1 = data1.get("responseData", {}).get("translatedText", "")
            if translated1 and translated1.lower() != text.lower() and "MYMEMORY WARNING" not in translated1.upper():
                return translated1.strip()
    except Exception:
        pass

    # 2. बॅकअप API (Google GTX)
    try:
        t_host = "translate." + "googleapis.com"
        url2 = f"https://{t_host}/translate_a/single?client=gtx&sl=en&tl={target_lang}&dt=t&q={encoded}"
        req2 = urllib.request.Request(url2, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        with urllib.request.urlopen(req2, timeout=10) as res2:
            data2 = json.loads(res2.read().decode('utf-8'))
            translated2 = "".join([part[0] for part in data2[0] if part[0]])
            if translated2.strip():
                return translated2.strip()
    except Exception:
        pass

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
                lower_source = source.lower()
                if any(bad in lower_title or bad in lower_source for bad in BLOCKED_WORDS):
                    continue
                if len(title) > 150:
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

def build_article(title, link, source):
    return {
        "title": title,
        "link": link,
        "source": source,
        "date": datetime.now(timezone.utc).strftime("%d %b %Y")
    }

def main():
    paths_output = {}
    total_count = 0
    
    for path_key, query in PATHS.items():
        items = fetch_english_news(query)
        en_items, mr_items, hi_items = [], [], []
        
        for item in items:
            en_title = item["title_en"]
            mr_title = translate_text(en_title, 'mr')
            time.sleep(0.2)
            hi_title = translate_text(en_title, 'hi')
            time.sleep(0.2)
            
            en_items.append(build_article(en_title, item["link"], item["source"]))
            mr_items.append(build_article(mr_title, item["link"], item["source"]))
            hi_items.append(build_article(hi_title, item["link"], item["source"]))
            total_count += 1
            
        paths_output[path_key] = {
            "en": en_items,
            "mr": mr_items,
            "hi": hi_items
        }

    if total_count > 0:
        os.makedirs("data", exist_ok=True)
        output = {
            "last_updated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            "paths": paths_output
        }
        with open("data/news.json", "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
        print(f"Successfully updated {total_count} articles across 16 paths in all 3 languages!")

if __name__ == "__main__":
    main()
