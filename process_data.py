import pandas as pd
from modules.nlp_processing import clean_text
from modules.classifier import classify, get_sentiment

df = pd.read_csv("scraped_petitions.csv")

df["clean"] = df["title"].apply(clean_text)
df["category"] = df["clean"].apply(classify)
df["sentiment"] = df["clean"].apply(get_sentiment)

df.to_csv("processed_petitions.csv", index=False)

print("NLP processing done!")