def categorize(title, description="", creator=""):
    text = (title + " " + description).lower()
    
    # Always tag India platform petitions as India
    if creator in ('IndiaPetitions', 'Jhatkaa', 'OpenPetition'):
        return 'India'
    
    if any(w in text for w in ['environment', 'forest', 'beach', 'ocean', 'climate', 'pollution', 'wind farm', 'water', 'kangaroo', 'animal', 'horse', 'wildlife', 'tree']):
        return 'Environment'
    elif any(w in text for w in ['education', 'school', 'university', 'student', 'college', 'learning']):
        return 'Education'
    elif any(w in text for w in ['women', 'gender', 'pay gap', 'feminist', 'equality', 'sexual abuse', 'trafficking', 'prostitution']):
        return 'Gender Equity'
    elif any(w in text for w in ['veteran', 'military', 'army', 'war', 'soldier', 'memorial']):
        return 'Veterans'
    elif any(w in text for w in ['human rights', 'prisoner', 'release', 'imprisoned', 'parole', 'justice', 'freedom', 'refugee']):
        return 'Human Rights'
    elif any(w in text for w in ['health', 'doctor', 'hospital', 'medical', 'fluoride', 'suicide']):
        return 'Healthcare'
    elif any(w in text for w in ['music', 'festival', 'movie', 'film', 'rock', 'jackson', 'adaptation', 'novel', 'culture', 'art']):
        return 'Culture'
    elif any(w in text for w in ['india', 'indian', 'delhi', 'mumbai', 'bangalore', 'karnataka', 'modi', 'hindu']):
        return 'India'
    elif any(w in text for w in ['policy', 'government', 'law', 'bill', 'ban', 'phone', 'solar', 'energy', 'political']):
        return 'Policy'
    else:
        return 'General'