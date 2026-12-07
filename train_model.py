import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import make_pipeline
import joblib
import os

def train():
    print("Training ML Classification Model...")
    
    # Larger synthetic dataset for better training
    data = {
        "text": [
            "protect the environment stop deforestation",
            "save the whales marine life conservation",
            "clean air act reduce emissions pollution",
            "stop the willow project oil drilling",
            "increase teacher pay education reform",
            "funding for public schools better education",
            "free college tuition cancel student debt",
            "protect our oceans from deep sea mining",
            "universal healthcare for all medical care",
            "reduce prescription drug costs pharma",
            "fund mental health services community",
            "ban animal cruelty testing cosmetics",
            "protect endangered species wildlife",
            "stricter gun control laws safety",
            "protect voting rights democracy",
            "end qualified immunity police reform",
            "increase the minimum wage living wage",
            "ban plastic bags pollution",
            "demand a ceasefire end civilian suffering",
            "justice for george floyd black lives matter"
        ],
        "category": [
            "Environment", "Environment", "Environment", "Environment",
            "Education", "Education", "Education",
            "Environment",
            "Health", "Health", "Health",
            "Animals", "Animals",
            "Policy", "Policy", "Policy", "Policy",
            "Environment", "Policy", "Policy"
        ]
    }
    
    df = pd.DataFrame(data)
    
    pipeline = make_pipeline(
        TfidfVectorizer(stop_words='english', ngram_range=(1, 2)),
        RandomForestClassifier(n_estimators=100, random_state=42)
    )
    
    pipeline.fit(df["text"], df["category"])
    
    os.makedirs("modules", exist_ok=True)
    joblib.dump(pipeline, "modules/category_model.pkl")
    print("Model saved to modules/category_model.pkl")

if __name__ == "__main__":
    train()
