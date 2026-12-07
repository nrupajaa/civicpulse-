import joblib
import os
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

model_path = os.path.join(os.path.dirname(__file__), "category_model.pkl")
if os.path.exists(model_path):
    category_model = joblib.load(model_path)
else:
    category_model = None
    
analyzer = SentimentIntensityAnalyzer()

def classify(text):
    if category_model is None:
        return "General"
    try:
        return category_model.predict([text])[0]
    except:
        return "General"

def get_sentiment(text):
    scores = analyzer.polarity_scores(text)
    compound = scores['compound']
    
    if compound >= 0.05:
        return "Positive"
    elif compound <= -0.05:
        return "Negative"
    else:
        return "Neutral"