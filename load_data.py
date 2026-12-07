import pandas as pd
from db import get_connection

# load main data
df = pd.read_csv("petitions_big.csv")

conn = get_connection()
df.to_sql("petitions", conn, if_exists="replace", index=False)

# load NLP data (optional)
try:
    proc = pd.read_csv("processed_petitions.csv")
    proc.to_sql("processed_petitions", conn, if_exists="replace", index=False)
except:
    print("No processed data found")

conn.close()

print("✅ Data loaded into database")