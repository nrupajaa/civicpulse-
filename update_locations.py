from db import get_connection
from modules.location_extractor import extract_location

def update_all_locations():
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute("SELECT id, title, description FROM petitions")
    petitions = cur.fetchall()
    
    updated_count = 0
    for p in petitions:
        pid, title, desc = p
        lat, lon = extract_location(title, desc)
        
        cur.execute("UPDATE petitions SET lat = ?, lon = ? WHERE id = ?", (lat, lon, pid))
        updated_count += 1
        
    conn.commit()
    conn.close()
    
    print(f"Successfully updated locations for {updated_count} petitions.")

if __name__ == "__main__":
    update_all_locations()
