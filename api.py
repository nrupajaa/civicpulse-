
from flask import Flask, jsonify, request
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from apscheduler.schedulers.background import BackgroundScheduler
from db import get_connection
from modules.indiapetitions import scrape_indiapetitions
from modules.openpetition import scrape_openpetition
from modules.jhatkaa import scrape_jhatkaa
from modules.translator import init_translation_table, get_translated_titles, LANGUAGES
from modules.notifications import notifications_bp, init_notification_tables, generate_notifications
from modules.parties import parties_bp, init_party_tables, generate_party_reminders
from modules.gopetition import scrape_gopetition
import uuid
import datetime

app = Flask(__name__)
CORS(app)

app.register_blueprint(notifications_bp)
app.register_blueprint(parties_bp)

init_notification_tables()
init_translation_table()
init_party_tables()

# Scheduler Setup
scheduler = BackgroundScheduler()

def run_scraper_job():
    print(f"[{datetime.datetime.now()}] Running background scraper for momentum tracking...")

    scrape_gopetition()
    scrape_indiapetitions()
    scrape_openpetition()
    scrape_jhatkaa()
    generate_notifications()
    generate_party_reminders()

scheduler.add_job(func=run_scraper_job, trigger="interval", seconds=60)
scheduler.start()


@app.route("/api/auth/register", methods=["POST"])
def register():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400

    conn = get_connection()
    cur = conn.cursor()

    try:
        pw_hash = generate_password_hash(password)
        cur.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, pw_hash)
        )
        conn.commit()

        token = str(uuid.uuid4())

        return jsonify({
            "message": "User created",
            "token": token,
            "username": username
        }), 201

    except Exception:
        return jsonify({"error": "Username already exists"}), 409

    finally:
        conn.close()


@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT id, username, password_hash FROM users WHERE username = ?",
        (username,)
    )

    user = cur.fetchone()
    conn.close()

    if user and check_password_hash(user[2], password):
        token = str(uuid.uuid4())

        return jsonify({
            "message": "Login successful",
            "token": token,
            "username": user[1]
        }), 200

    return jsonify({"error": "Invalid username or password"}), 401


@app.route("/api/petitions/trending")
def get_trending():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM petitions")
    rows = cur.fetchall()
    columns = [desc[0] for desc in cur.description]

    petitions = [dict(zip(columns, row)) for row in rows]

    for p in petitions:
        cur.execute("""
            SELECT signatures, timestamp
            FROM petition_history
            WHERE petition_id = ?
            ORDER BY timestamp DESC
            LIMIT 2
        """, (p['id'],))

        history = cur.fetchall()

        if len(history) == 2:
            current_sigs = history[0][0]
            prev_sigs = history[1][0]
            velocity = current_sigs - prev_sigs

        elif len(history) == 1:
            current_sigs = history[0][0]
            velocity = 0

        else:
            current_sigs = 0
            velocity = 0

        p['current_signatures'] = current_sigs
        p['momentum_score'] = velocity
        p['surge'] = velocity > 500

    conn.close()

    petitions.sort(
        key=lambda x: x['momentum_score'],
        reverse=True
    )

    return jsonify(petitions)


@app.route("/api/insights")
def get_insights():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT category, COUNT(*) as count
        FROM petitions
        GROUP BY category
    """)

    categories = [
        {"name": row[0], "value": row[1]}
        for row in cur.fetchall()
    ]

    cur.execute("""
        SELECT sentiment, COUNT(*) as count
        FROM petitions
        GROUP BY sentiment
    """)

    sentiments = [
        {"name": row[0], "value": row[1]}
        for row in cur.fetchall()
    ]

    conn.close()

    return jsonify({
        "categories": categories,
        "sentiments": sentiments
    })


@app.route("/api/analytics/timeline")
def get_timeline():
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT hr, SUM(new_sigs) as total_new_signatures
            FROM (
                SELECT
                    strftime('%Y-%m-%d %H:00', timestamp) as hr,
                    petition_id,
                    MAX(signatures) - MIN(signatures) as new_sigs
                FROM petition_history
                WHERE timestamp >= datetime('now', '-30 days')
                GROUP BY petition_id, strftime('%Y-%m-%d %H:00', timestamp)
            )
            GROUP BY hr
            ORDER BY hr ASC
        """)

        hourly_totals = cur.fetchall()

        cur.execute("""
            SELECT hr, COUNT(*) as surge_count
            FROM (
                SELECT
                    strftime('%Y-%m-%d %H:00', timestamp) as hr,
                    petition_id,
                    MAX(signatures) - MIN(signatures) as velocity
                FROM petition_history
                WHERE timestamp >= datetime('now', '-30 days')
                GROUP BY petition_id, strftime('%Y-%m-%d %H:00', timestamp)
                HAVING velocity > 500
            )
            GROUP BY hr
            ORDER BY hr ASC
        """)

        surge_counts = cur.fetchall()
        conn.close()

        timeline_dict = {}

        for row in hourly_totals:
            hr, total = row[0], row[1]
            timeline_dict[hr] = {
                "time": hr,
                "total_signatures": total,
                "surge_count": 0
            }

        for row in surge_counts:
            hr, count = row[0], row[1]

            if hr in timeline_dict:
                timeline_dict[hr]["surge_count"] = count
            else:
                timeline_dict[hr] = {
                    "time": hr,
                    "total_signatures": 0,
                    "surge_count": count
                }

        sorted_timeline = [
            timeline_dict[k]
            for k in sorted(timeline_dict.keys())
        ]

        return jsonify(sorted_timeline)

    except Exception as e:
        print(f"Timeline error: {e}")
        return jsonify([])


@app.route("/api/analytics/platforms")
def get_platforms():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            CASE
                WHEN creator = 'GoPetition' THEN 'GoPetition'
                WHEN creator = 'IndiaPetitions' THEN 'IndiaPetitions'
                WHEN creator = 'OpenPetition' THEN 'OpenPetition'
                WHEN creator = 'Jhatkaa' THEN 'Jhatkaa'
                ELSE 'Other'
            END as platform,
            COUNT(*) as count
        FROM petitions
        GROUP BY platform
    """)

    data = [
        {"name": row[0], "value": row[1]}
        for row in cur.fetchall()
    ]

    conn.close()

    return jsonify(data)


@app.route("/api/analytics/surgerate")
def get_surgerate():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id FROM petitions")
    petitions = cur.fetchall()

    total = len(petitions)
    surging = 0

    for p in petitions:
        cur.execute("""
            SELECT signatures
            FROM petition_history
            WHERE petition_id = ?
            ORDER BY timestamp DESC
            LIMIT 2
        """, (p[0],))

        hist = cur.fetchall()

        if len(hist) == 2 and (hist[0][0] - hist[1][0]) > 500:
            surging += 1

    conn.close()

    return jsonify({
        "total_tracked": total,
        "surging_now": surging
    })


@app.route("/api/analytics/milestones")
def get_milestones():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, url, title, target_signatures
        FROM petitions
    """)

    petitions = cur.fetchall()
    results = []

    for p in petitions:
        pid, url, title, target = p

        cur.execute("""
            SELECT signatures
            FROM petition_history
            WHERE petition_id = ?
            ORDER BY timestamp DESC
            LIMIT 1
        """, (pid,))

        hist = cur.fetchone()
        current_sigs = hist[0] if hist else 0

        milestones = [10000, 50000, 100000]

        next_milestone = next(
            (m for m in milestones if m > current_sigs),
            target if target > current_sigs else current_sigs + 10000
        )

        progress = (
            (current_sigs / next_milestone) * 100
            if next_milestone > 0 else 0
        )

        results.append({
            "id": pid,
            "url": url,
            "title": title,
            "current_signatures": current_sigs,
            "target_signatures": next_milestone,
            "progress": min(100, round(progress, 1))
        })

    conn.close()

    results.sort(
        key=lambda x: x["progress"],
        reverse=True
    )

    return jsonify(results[:10])


@app.route("/api/analytics/geospatial")
def get_geospatial():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, title, lat, lon
        FROM petitions
        WHERE lat IS NOT NULL AND lon IS NOT NULL
    """)

    petitions = cur.fetchall()
    results = []

    for p in petitions:
        pid, title, lat, lon = p

        cur.execute("""
            SELECT signatures
            FROM petition_history
            WHERE petition_id = ?
            ORDER BY timestamp DESC
            LIMIT 2
        """, (pid,))

        hist = cur.fetchall()

        current_sigs = hist[0][0] if len(hist) > 0 else 0
        momentum = (
            hist[0][0] - hist[1][0]
            if len(hist) == 2 else 0
        )

        results.append({
            "id": pid,
            "title": title,
            "lat": lat,
            "lon": lon,
            "current_signatures": current_sigs,
            "momentum_score": momentum,
            "surge": momentum > 500
        })

    conn.close()

    return jsonify(results)


@app.route("/api/languages")
def get_languages():
    return jsonify(LANGUAGES)


@app.route("/api/translate/titles")
def translate_titles():
    lang = request.args.get("lang", "en")

    if lang not in LANGUAGES:
        return jsonify({"error": "Unsupported language"}), 400

    return jsonify(get_translated_titles(lang))


if __name__ == "__main__":
    app.run(port=5000)
