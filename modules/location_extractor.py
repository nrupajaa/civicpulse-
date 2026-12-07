
import re

LOCATIONS = {
    "mumbai": (19.0760, 72.8777),
    "delhi": (28.7041, 77.1025),
    "new delhi": (28.6139, 77.2090),
    "bangalore": (12.9716, 77.5946),
    "bengaluru": (12.9716, 77.5946),
    "chennai": (13.0827, 80.2707),
    "hyderabad": (17.3850, 78.4867),
    "kolkata": (22.5726, 88.3639),
    "pune": (18.5204, 73.8567),
    "ahmedabad": (23.0225, 72.5714),
    "kerala": (10.8505, 76.2711),
    "goa": (15.2993, 74.1240),
    "punjab": (31.1471, 75.3412),
    "rajasthan": (27.0238, 74.2179),
    "assam": (26.2006, 92.9376),
    "bihar": (25.0961, 85.3131),
    "gujarat": (22.2587, 71.1924),
    "odisha": (20.9517, 85.0985),
    "kashmir": (33.7782, 76.5762),
    "manipur": (24.6637, 93.9063),
    "aarey": (19.1458, 72.8727),
    "yamuna": (28.5355, 77.2410),
    "ganges": (25.3176, 83.0039),
    "ganga": (25.3176, 83.0039),
    "lucknow": (26.8467, 80.9462),
    "jaipur": (26.9124, 75.7873),
    "mysore": (12.2958, 76.6394),
    "mysuru": (12.2958, 76.6394),
    "kochi": (9.9312, 76.2673),
    "indore": (22.7196, 75.8577),
    "nagpur": (21.1458, 79.0882),
    "chandigarh": (30.7333, 76.7794),
    "varanasi": (25.3176, 82.9739),
    "srinagar": (34.0837, 74.7973),
    "visakhapatnam": (17.6868, 83.2185),
    "vijayawada": (16.5062, 80.6480),
    "bangladesh": (23.6850, 90.3563),
    "pakistan": (30.3753, 69.3451),
    "london": (51.5074, -0.1278),
    "new york": (40.7128, -74.0060),
    "paris": (48.8566, 2.3522),
    "sydney": (-33.8688, 151.2093),
    "toronto": (43.6510, -79.3470),
    "chicago": (41.8781, -87.6298),
    "los angeles": (34.0522, -118.2437)
}

def extract_location(title, description):
    text = f"{title} {description}".lower()

    for keyword in sorted(LOCATIONS.keys(), key=len, reverse=True):
        if re.search(r'\b' + re.escape(keyword) + r'\b', text):
            return LOCATIONS[keyword]

    return None, None
