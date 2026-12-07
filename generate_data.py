import pandas as pd
import random

titles = ["Save Lakes", "Education Reform", "Animal Safety", "Healthcare", "Clean Air"]
categories = ["Environment", "Education", "Animals", "Health", "Policy"]

cities = [
    ("Bangalore", 12.97, 77.59),
    ("Delhi", 28.61, 77.20),
    ("Mumbai", 19.07, 72.87),
]

data = []

for pid in range(1, 30):
    title = random.choice(titles)
    category = random.choice(categories)
    city, lat, lon = random.choice(cities)

    signatures = 50

    for t in range(1, 20):
        signatures += random.randint(20, 150)
        link = f"https://www.change.org/p/{title.replace(' ', '-').lower()}"
        data.append([pid, title, category, signatures, t, lat, lon, link])

df = pd.DataFrame(data, columns=["petition_id","title","category","signatures","time","lat","lon","link"])
df.to_csv("petitions_big.csv", index=False)

print("Dataset created!")