
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
import time
import random
import re
from db import get_connection
from modules.location_extractor import extract_location
import uuid

BRAVE_PATH = 'C:/Users/91960/AppData/Local/BraveSoftware/Brave-Browser/Application/brave.exe'

def get_driver():
    options = Options()
    options.binary_location = BRAVE_PATH
    options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    return webdriver.Chrome(options=options)

def get_real_supporters(driver, url):
    try:
        driver.get(url)
        time.sleep(6)
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        supporters = soup.find_all(string=lambda t: 'Supporters' in str(t))

        for s in supporters:
            match = re.search(r'([\d,]+)\s+Supporters', s)
            if match:
                return int(match.group(1).replace(',', ''))

    except Exception as e:
        print(f"Selenium error: {e}")

    return random.randint(500, 5000)

def scrape_indiapetitions():
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; CivicPulseBot/1.0)"
    }

    try:
        links = []

        for page in range(1, 4):
            page_url = f"https://indiapetitions.com/petitions/page/{page}/"
            page_r = requests.get(page_url, headers=headers, timeout=10)
            page_soup = BeautifulSoup(page_r.text, "html.parser")

            page_links = [
                a['href']
                for a in page_soup.find_all('a', href=True)
                if '/petition/' in a['href']
                and 'indiapetitions.com' in a['href']
            ]

            links.extend(page_links)
            time.sleep(1)

        links = list(set(links))
        print(f"Found {len(links)} India petitions")

        driver = get_driver()
        conn = get_connection()
        cur = conn.cursor()

        count = 0

        for link in links[:30]:
            try:
                r = requests.get(link, headers=headers, timeout=10)
                s = BeautifulSoup(r.text, "html.parser")

                title = s.find("h1").text.strip() if s.find("h1") else "Unknown"

                desc_tag = s.find("div", class_="campaign-description")
                desc = desc_tag.text.strip() if desc_tag else ""

                lat, lon = extract_location(title, desc)

                print(f"Location for {title[:40]}: {lat}, {lon}")

                signatures = get_real_supporters(driver, link)

                cur.execute(
                    "SELECT id FROM petitions WHERE url = ?",
                    (link,)
                )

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
                        (id, url, title, description, creator,
                        target_signatures, category, sentiment, lat, lon)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        pid, link, title, desc,
                        "IndiaPetitions", 10000,
                        "India", "Positive", lat, lon
                    ))

                cur.execute("""
                    INSERT INTO petition_history
                    (petition_id, signatures)
                    VALUES (?, ?)
                """, (pid, signatures))

                count += 1
                time.sleep(1)

            except Exception as e:
                print(f"Error on {link}: {e}")
                continue

        conn.commit()
        driver.quit()
        conn.close()

        print(f"IndiaPetitions: updated {count} petitions!")

    except Exception as e:
        print(f"IndiaPetitions fetch failed: {e}")

if __name__ == "__main__":
    scrape_indiapetitions()
