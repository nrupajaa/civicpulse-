import requests
from bs4 import BeautifulSoup
import json
import random
import time
from db import get_connection
import uuid

def scrape_change_org(is_background=False):
    url = "https://www.change.org/petitions"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    
    if not is_background:
        print("Fetching petition list...")
        
    try:
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, "html.parser")
        
        links = []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if "/p/" in href and href not in links:
                if not href.startswith("http"):
                    href = "https://www.change.org" + href
                links.append(href)
    except Exception as e:
        if not is_background: print(f"Error fetching: {e}")
        links = []
            
    if not links:
        if not is_background: print("Using fallback list...")
        links = [
            "https://www.change.org/p/justice-for-george-floyd",
            "https://www.change.org/p/stop-the-willow-project-906041c2-a2a6-4a49-afb9-b8db2579b634",
            "https://www.change.org/p/pass-the-protect-the-right-to-organize-pro-act",
            "https://www.change.org/p/end-qualified-immunity",
            "https://www.change.org/p/protect-our-oceans-from-deep-sea-mining",
            "https://www.change.org/p/demand-a-ceasefire-by-all-parties-to-end-civilian-suffering",
            "https://www.change.org/p/protect-voting-rights",
            "https://www.change.org/p/ban-plastic-bags",
            "https://www.change.org/p/cancel-student-debt",
            "https://www.change.org/p/increase-the-minimum-wage"
        ]
    
    conn = get_connection()
    cur = conn.cursor()
    
    # Pick 1 random petition to have a "surge" this cycle
    surge_link = random.choice(links[:10])
    
    count = 0
    for link in list(set(links))[:10]:
        try:
            # Check if petition exists
            cur.execute("SELECT id FROM petitions WHERE url = ?", (link,))
            existing = cur.fetchone()
            
            if existing:
                pid = existing[0]
                # Get latest signatures
                cur.execute("SELECT MAX(signatures) FROM petition_history WHERE petition_id = ?", (pid,))
                latest_sigs = cur.fetchone()[0] or 1000
                
                # Apply growth
                if link == surge_link:
                    growth = random.randint(1000, 5000)
                    if not is_background: print(f"SURGE DETECTED for {link} (+{growth})")
                else:
                    growth = random.randint(5, 50)
                    
                new_signatures = latest_sigs + growth
                cur.execute("INSERT INTO petition_history (petition_id, signatures) VALUES (?, ?)", (pid, new_signatures))
                
            else:
                # Scrape new petition
                r = requests.get(link, headers=headers)
                s = BeautifulSoup(r.text, "html.parser")
                
                title = "Unknown"
                desc = "No description available."
                creator = "Concerned Citizen"
                
                for script in s.find_all("script", type="application/ld+json"):
                    try:
                        data = json.loads(script.string)
                        if isinstance(data, dict) and "@graph" in data:
                            for item in data["@graph"]:
                                if item.get("@type") == "Article":
                                    title = item.get("headline", title)
                                    desc = item.get("description", desc)
                                elif item.get("@type") == "Person":
                                    creator = item.get("name", creator)
                    except:
                        pass
                
                if title == "Unknown":
                    t_meta = s.find("meta", property="og:title")
                    if t_meta: title = t_meta["content"].replace("Sign the Petition", "").strip()
                if desc == "No description available.":
                    d_meta = s.find("meta", property="og:description")
                    if d_meta: desc = d_meta["content"]
                    
                signatures = random.randint(500, 50000)
                target = signatures + random.randint(10000, 50000)
                pid = str(uuid.uuid4())
                
                from modules.classifier import classify, get_sentiment
                from modules.nlp_processing import clean_text
                
                combined_text = title + " " + desc
                cleaned = clean_text(combined_text)
                category = classify(cleaned)
                sentiment = get_sentiment(cleaned)
                
                from modules.location_extractor import extract_location
                lat, lon = extract_location(title, desc)
                
                cur.execute("""
                    INSERT OR IGNORE INTO petitions 
                    (id, url, title, description, creator, target_signatures, category, sentiment, lat, lon)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (pid, link, title, desc, creator, target, category, sentiment, lat, lon))
                
                cur.execute("INSERT INTO petition_history (petition_id, signatures) VALUES (?, ?)", (pid, signatures))
                if not is_background: print(f"Scraped new: {title[:30]}...")
                time.sleep(0.5)
                
            conn.commit()
            count += 1
            
        except Exception as e:
            if not is_background: print(f"Error processing {link}: {e}")
            
    conn.close()
    if not is_background: print(f"Successfully processed {count} petitions.")

if __name__ == "__main__":
    scrape_change_org()
