#!/usr/bin/env python3
"""
Shab Daily Alert Bot
--------------------
প্রতিদিন সকালে ফ্রান্সের খবর (RSS) + Fontenay-sous-Bois চাকরির লিংক
Telegram-এ পাঠায় এবং dashboard/alerts.json আপডেট করে।

চালানোর নিয়ম:
  - GitHub Actions অটোমেটিক চালায় (দেখুন .github/workflows/daily-alert.yml)
  - নিজে টেস্ট:  python3 telegram-bot/bot.py
    (TELEGRAM_BOT_TOKEN ও TELEGRAM_CHAT_ID env না থাকলে শুধু
     dashboard ডেটা তৈরি হবে, Telegram-এ কিছু যাবে না — dry run)

শুধু Python standard library ব্যবহার করা হয়েছে, কিছু install লাগবে না।
"""

import json
import os
import sys
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALERTS_PATH = os.path.join(BASE, "dashboard", "alerts.json")

# --- খবরের RSS সোর্স (পাবলিক ফিড) ---
NEWS_FEEDS = [
    ("France Info", "https://www.francetvinfo.fr/titres.rss"),
    ("Le Monde", "https://www.lemonde.fr/rss/une.xml"),
    ("France 24", "https://www.france24.com/fr/rss"),
]

# --- চাকরির সার্চ লিংক (Fontenay-sous-Bois ও আশেপাশে, শাহাবের পদের জন্য) ---
JOB_LINKS = [
    ("France Travail — Responsable restauration",
     "https://candidat.francetravail.fr/offres/recherche?motsCles=responsable%20restauration&lieux=94033"),
    ("France Travail — Réceptionniste hôtel",
     "https://candidat.francetravail.fr/offres/recherche?motsCles=r%C3%A9ceptionniste%20h%C3%B4tel&lieux=94033"),
    ("France Travail — Commis de cuisine",
     "https://candidat.francetravail.fr/offres/recherche?motsCles=commis%20de%20cuisine&lieux=94033"),
    ("Hellowork — Restauration Fontenay-sous-Bois",
     "https://www.hellowork.com/fr-fr/emploi/recherche.html?k=restauration&l=Fontenay-sous-Bois"),
    ("Indeed — Manager restaurant Fontenay-sous-Bois",
     "https://fr.indeed.com/jobs?q=manager+restaurant&l=Fontenay-sous-Bois"),
    ("Indeed — Réceptionniste Paris",
     "https://fr.indeed.com/jobs?q=r%C3%A9ceptionniste+h%C3%B4tel&l=Paris"),
]

HEADERS = {"User-Agent": "Mozilla/5.0 (ShabAlertBot/1.0)"}


def fetch_news(limit_per_feed=5):
    """RSS ফিড থেকে খবরের শিরোনাম আনে। একটা ফিড fail করলেও বাকিগুলো চলবে।"""
    news = []
    seen = set()
    for source, url in NEWS_FEEDS:
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = resp.read()
            root = ET.fromstring(data)
            count = 0
            for item in root.iter("item"):
                title = (item.findtext("title") or "").strip()
                link = (item.findtext("link") or "").strip()
                if not title or title in seen:
                    continue
                seen.add(title)
                news.append({"title": title, "link": link, "source": source})
                count += 1
                if count >= limit_per_feed:
                    break
            print(f"[news] {source}: {count} headlines")
        except Exception as e:
            print(f"[news] {source} FAILED: {e}", file=sys.stderr)
    return news


def build_message(news, now):
    date_str = now.strftime("%d/%m/%Y")
    lines = [
        f"🌅 সুপ্রভাত শাহাব! আজকের আপডেট — {date_str}",
        "",
        "📰 ফ্রান্সের খবর:",
    ]
    if news:
        for n in news[:8]:
            lines.append(f"• {n['title']} ({n['source']})")
            if n["link"]:
                lines.append(f"  {n['link']}")
    else:
        lines.append("• আজ খবর আনা যায়নি, পরে আবার চেষ্টা হবে।")
    lines += ["", "💼 আজকের চাকরি খুঁজুন (Fontenay-sous-Bois):"]
    for label, url in JOB_LINKS:
        lines.append(f"• {label}")
        lines.append(f"  {url}")
    lines += ["", "🤖 Shab Alert Bot · Dashboard: https://sbnbd1.github.io/Shab-project-/dashboard/"]
    return "\n".join(lines)


def write_dashboard(news, now):
    payload = {
        "updated": now.isoformat(),
        "news": news,
        "jobs": [{"label": label, "url": url} for label, url in JOB_LINKS],
    }
    os.makedirs(os.path.dirname(ALERTS_PATH), exist_ok=True)
    with open(ALERTS_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
    print(f"[dashboard] wrote {ALERTS_PATH}")


def send_telegram(text):
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        print("[telegram] token/chat_id নেই — dry run, মেসেজ পাঠানো হয়নি।")
        return False
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = urllib.parse.urlencode({
        "chat_id": chat_id,
        "text": text,
        "disable_web_page_preview": "true",
    }).encode()
    req = urllib.request.Request(url, data=data, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        result = json.loads(resp.read().decode())
    if result.get("ok"):
        print("[telegram] মেসেজ পাঠানো হয়েছে ✅")
        return True
    print(f"[telegram] FAILED: {result}", file=sys.stderr)
    return False


def main():
    now = datetime.now(timezone.utc)
    news = fetch_news()
    write_dashboard(news, now)
    message = build_message(news, now)
    print("\n--- MESSAGE PREVIEW ---\n" + message + "\n-----------------------\n")
    send_telegram(message)
    return 0


if __name__ == "__main__":
    sys.exit(main())
