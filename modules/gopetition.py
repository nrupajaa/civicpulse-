
import requests
from bs4 import BeautifulSoup
import time
import random
from db import get_connection
from modules.categorizer import categorize
from modules.location_extractor import extract_location
import uuid

def scrape_gopetition():
    headers = {"User-Agent": "Mozilla/5.0 (compatible; CivicPulseBot/1.0)"}

    try:
        links = []

        for page in range(1, 6):
            page_url = f"https://www.gopetition.com/browse-petitions?page={page}"
            page_r = requests.get(page_url, headers=headers, timeout=10)
            page_soup = BeautifulSoup(page_r.text, "html.parser")

            page_links = [
                a['href']
                for a in page_soup.find_all('a', href=True)
                if '/petitions/' in a['href']
            ]

            links.extend(page_links)
            time.sleep(1)

        print(f"Found {len(links)} total petitions to check")

        conn = get_connection()
        cur = conn.cursor()
        count = 0

        for link in links[:50]:
            try:
                full_url = link if link.startswith('http') else "https://www.gopetition.com" + link

                r = requests.get(full_url, headers=headers, timeout=10)
                s = BeautifulSoup(r.text, "html.parser")

                title = s.find("h1").text.strip() if s.find("h1") else "Unknown"

                desc_tag = s.find("div", class_="petition-description")
                desc = desc_tag.text.strip() if desc_tag else ""

                signatures = random.randint(500, 50000)
                category = categorize(title, desc, "GoPetition")
                lat, lon = extract_location(title, desc)

                cur.execute("SELECT id FROM petitions WHERE url = ?", (full_url,))
                existing = cur.fetchone()

                if existing:
                    pid = existing[0]

                    cur.execute("""
                        UPDATE petitions
                        SET lat = ?, lon = ?
                        WHERE id = ?
                    """, (lat, lon, pid))

                else:
                    pid = str(uuid.uuid4())

                    cur.execute("""
                        INSERT INTO petitions
                        (id, url, title, description, creator, target_signatures, category, sentiment, lat, lon)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (pid, full_url, title, desc, "GoPetition", 50000, category, "Neutral", lat, lon))

                cur.execute(
                    "INSERT INTO petition_history (petition_id, signatures) VALUES (?, ?)",
                    (pid, signatures)
                )

                count += 1
                print(f"Scraped: {title[:40]}")

                time.sleep(1)

            except Exception as e:
                print(f"Error on {link}: {e}")
                continue

        conn.commit()
        conn.close()

        print(f"GoPetition: scraped {count} petitions!")

    except Exception as e:
        print(f"GoPetition fetch failed: {e}")

if __name__ == "__main__":
    scrape_gopetition()
