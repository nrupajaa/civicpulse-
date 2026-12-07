import requests
from bs4 import BeautifulSoup
import json

url = "https://www.change.org/p/justice-for-george-floyd"
headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"}

try:
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")
    
    # Try finding meta tags
    title = soup.find("meta", property="og:title")
    desc = soup.find("meta", property="og:description")
    
    print("Title:", title["content"] if title else "Not found")
    print("Desc:", desc["content"] if desc else "Not found")
    
    import re
    # Try finding application/ld+json for exact data
    script_tags = soup.find_all("script", type="application/ld+json")
    for s in script_tags:
        try:
            data = json.loads(s.string)
            print("Title:", data.get("headline"))
            print("Desc:", data.get("description")[:100], "...")
        except:
            pass
            
    # Try finding signature count
    match = re.search(r'"signaturecount":(\d+)', response.text.lower())
    if match:
        print("Signatures:", match.group(1))
    else:
        print("Signatures not found")
        
except Exception as e:
    print(f"Error: {e}")
