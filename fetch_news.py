import json, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone

BASE = "".join(["https://", "news.google.", "com/rss/search?q="])
FEEDS = {
    "mr": BASE + "IT+jobs+OR+career+OR+technology+when:7d&hl=mr&gl=IN&ceid=IN:mr",
    "hi": BASE + "IT+jobs+OR+career+OR+AI+hiring+when:7d&hl=hi&gl=IN&ceid=IN:hi",
    "en": BASE + "fresher+hiring+OR+AI+career+India+when:7d&hl=en-IN&gl=IN&ceid=IN:en"
}
BLOCKLIST = ["betting", "gambling", "casino", "numerology", "horoscope", "astrology", "राशिभविष्य", "राशीभविष्य", "ज्योतिष", "राशी",
 "rummy", "lottery", "scam", "जुगार", "सट्टा"]

result = {
    "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    "news": {"mr": [], "hi": [], "en": []}
}

for lang, url in FEEDS.items():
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
            result["news"][lang].append({"title": title, "link": link, "source": source})
            if len(result["news"][lang]) >= 10:
                break
    except Exception:
        pass

if any(result["news"][l] for l in FEEDS):
    with open("data/news.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
