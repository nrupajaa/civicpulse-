from db import get_connection

def test_timeline():
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            SELECT strftime('%Y-%m-%d %H:00:00', timestamp) as hour, 
                   SUM(max_sigs) as total_signatures
            FROM (
                SELECT petition_id, strftime('%Y-%m-%d %H:00:00', timestamp) as hour, MAX(signatures) as max_sigs
                FROM petition_history
                WHERE timestamp >= datetime('now', '-24 hours')
                GROUP BY petition_id, hour
            )
            GROUP BY hour
            ORDER BY hour ASC
        """)
        hourly_totals = cur.fetchall()
        print("Hourly totals:", hourly_totals)
        
        cur.execute("""
            SELECT hour, COUNT(*) as surge_count
            FROM (
                SELECT petition_id, strftime('%Y-%m-%d %H:00:00', timestamp) as hour,
                       (MAX(signatures) - MIN(signatures)) as velocity
                FROM petition_history
                WHERE timestamp >= datetime('now', '-24 hours')
                GROUP BY petition_id, hour
                HAVING velocity > 500
            )
            GROUP BY hour
            ORDER BY hour ASC
        """)
        surge_counts = cur.fetchall()
        print("Surge counts:", surge_counts)
    except Exception as e:
        print("Error:", e)

test_timeline()
