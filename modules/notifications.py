
import secrets
import datetime
import requests
from flask import Blueprint, jsonify, request
from db import get_connection

notifications_bp = Blueprint("notifications", __name__)

MILESTONES = [10000, 50000, 100000]   # same milestones as the Milestone Proximity chart
SURGE_THRESHOLD = 500                 # same surge threshold as the rest of CivicPulse
ACTIVITY_MIN_GAIN = 25                # minimum new signatures to notify followers
MAX_MILESTONE_PER_CYCLE = 3           # caps, because GoPetition numbers are simulated
MAX_TRENDING_PER_CYCLE = 2            # and would otherwise flood every user


def _conn():
    conn = get_connection()
    conn.execute("PRAGMA busy_timeout = 30000")  # wait up to 30s if a scraper is writing
    return conn


def init_notification_tables():
    conn = _conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            type TEXT NOT NULL,
            title TEXT NOT NULL,
            message TEXT,
            petition_id TEXT,
            is_read INTEGER DEFAULT 0,
            dedupe_key TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            UNIQUE (username, dedupe_key)
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notification_settings (
            username TEXT PRIMARY KEY,
            enabled INTEGER DEFAULT 1,
            push_enabled INTEGER DEFAULT 0,
            push_topic TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS followed_petitions (
            username TEXT NOT NULL,
            petition_id TEXT NOT NULL,
            PRIMARY KEY (username, petition_id)
        )
    """)
    conn.commit()
    conn.close()


# ---------------- phone push (ntfy.sh) ----------------
def send_push(topic, title, message, click_url=None):
    payload = {"topic": topic, "title": title[:200], "message": message[:500], "tags": ["bell"]}
    if click_url:
        payload["click"] = click_url
    try:
        r = requests.post("https://ntfy.sh", json=payload, timeout=5)
        return r.status_code == 200
    except Exception as e:
        print(f"Push error: {e}")
        return False


# ---------------- generating notifications from scraper data ----------------
def _short(text, n=80):
    text = (text or "").strip()
    return text if len(text) <= n else text[: n - 1] + "…"


def generate_notifications():
    """Call once after each scraper cycle. Never raises."""
    try:
        _generate()
    except Exception as e:
        print(f"Notification generation error: {e}")


def _generate():
    conn = _conn()
    cur = conn.cursor()

    cur.execute("""
        SELECT u.username FROM users u
        LEFT JOIN notification_settings s ON s.username = u.username
        WHERE COALESCE(s.enabled, 1) = 1
    """)
    users = [r[0] for r in cur.fetchall()]
    if not users:
        conn.close()
        return
    enabled = set(users)

    followers = {}
    cur.execute("SELECT username, petition_id FROM followed_petitions")
    for u, pid in cur.fetchall():
        if u in enabled:
            followers.setdefault(pid, []).append(u)

    cur.execute("""
        SELECT username, push_topic FROM notification_settings
        WHERE enabled = 1 AND push_enabled = 1 AND push_topic IS NOT NULL
    """)
    topics = dict(cur.fetchall())

    now = datetime.datetime.now(datetime.timezone.utc)
    today = now.strftime("%Y-%m-%d")
    this_hour = now.strftime("%Y-%m-%d %H")

    cur.execute("SELECT id, title, url FROM petitions")
    milestone_ev, trending_ev, activity_ev = [], [], []
    for pid, title, url in cur.fetchall():
        cur.execute(
            "SELECT signatures FROM petition_history WHERE petition_id = ? "
            "ORDER BY timestamp DESC, id DESC LIMIT 2", (pid,))
        hist = cur.fetchall()
        if len(hist) < 2:
            continue
        now_sigs, prev_sigs = hist[0][0] or 0, hist[1][0] or 0
        gain = now_sigs - prev_sigs
        crossed = [m for m in MILESTONES if prev_sigs < m <= now_sigs]
        if crossed:
            milestone_ev.append((max(crossed), now_sigs, pid, title, url))
        if gain > SURGE_THRESHOLD:
            trending_ev.append((gain, pid, title, url))
        if gain >= ACTIVITY_MIN_GAIN and pid in followers:
            activity_ev.append((gain, now_sigs, pid, title, url))

    inserted = []  # (username, title, message, url) for push after commit

    def notify(usernames, ntype, ntitle, message, pid, key, url):
        count = 0
        for u in usernames:
            cur.execute(
                "INSERT OR IGNORE INTO notifications "
                "(username, type, title, message, petition_id, dedupe_key) VALUES (?, ?, ?, ?, ?, ?)",
                (u, ntype, ntitle, message, pid, key))
            if cur.rowcount == 1:
                count += 1
                inserted.append((u, ntitle, message, url))
        return count

    fired = 0
    for m, sigs, pid, title, url in sorted(milestone_ev, key=lambda e: (-e[0], -e[1])):
        if fired >= MAX_MILESTONE_PER_CYCLE:
            break
        msg = f"\"{_short(title)}\" just crossed {m:,} signatures."
        if notify(users, "milestone", "Milestone reached", msg, pid, f"milestone:{pid}:{m}", url):
            fired += 1

    fired = 0
    for gain, pid, title, url in sorted(trending_ev, key=lambda e: -e[0]):
        if fired >= MAX_TRENDING_PER_CYCLE:
            break
        msg = f"\"{_short(title)}\" gained {gain:,} signatures since the last check."
        if notify(users, "trending", "Trending petition", msg, pid, f"trending:{pid}:{today}", url):
            fired += 1

    for gain, sigs, pid, title, url in activity_ev:
        msg = f"\"{_short(title)}\" gained {gain:,} new signatures (now {sigs:,})."
        notify(followers[pid], "activity", "Update on a petition you follow", msg, pid,
               f"activity:{pid}:{this_hour}", url)

    conn.commit()
    conn.close()

    for u, ntitle, msg, url in inserted:
        if u in topics:
            send_push(topics[u], ntitle, msg, url)


# ---------------- API routes ----------------
def _body():
    return request.get_json(silent=True) or {}


def _user_exists(cur, username):
    if not username:
        return False
    cur.execute("SELECT 1 FROM users WHERE username = ?", (username,))
    return cur.fetchone() is not None


@notifications_bp.route("/api/notifications")
def list_notifications():
    username = request.args.get("username", "").strip()
    conn = _conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT n.id, n.type, n.title, n.message, n.petition_id, n.is_read, n.created_at, p.url
        FROM notifications n LEFT JOIN petitions p ON p.id = n.petition_id
        WHERE n.username = ? ORDER BY n.id DESC LIMIT 50
    """, (username,))
    items = [{"id": r[0], "type": r[1], "title": r[2], "message": r[3], "petition_id": r[4],
              "is_read": bool(r[5]), "created_at": r[6], "url": r[7]} for r in cur.fetchall()]
    cur.execute("SELECT COUNT(*) FROM notifications WHERE username = ? AND is_read = 0", (username,))
    unread = cur.fetchone()[0]
    conn.close()
    return jsonify({"unread": unread, "items": items})


@notifications_bp.route("/api/notifications/read", methods=["POST"])
def mark_read():
    data = _body()
    username = (data.get("username") or "").strip()
    nid = data.get("id")
    conn = _conn()
    cur = conn.cursor()
    if nid is not None:
        cur.execute("UPDATE notifications SET is_read = 1 WHERE id = ? AND username = ?", (nid, username))
    else:
        cur.execute("UPDATE notifications SET is_read = 1 WHERE username = ?", (username,))
    conn.commit()
    conn.close()
    return jsonify({"ok": True})


def _settings_dict(cur, username):
    cur.execute("SELECT enabled, push_enabled, push_topic FROM notification_settings WHERE username = ?", (username,))
    row = cur.fetchone()
    if not row:
        return {"enabled": True, "push_enabled": False, "push_topic": None}
    return {"enabled": bool(row[0]), "push_enabled": bool(row[1]), "push_topic": row[2]}


@notifications_bp.route("/api/notifications/settings", methods=["GET", "POST"])
def notification_settings():
    if request.method == "GET":
        username = request.args.get("username", "").strip()
        conn = _conn()
        cur = conn.cursor()
        result = _settings_dict(cur, username)
        conn.close()
        return jsonify(result)

    data = _body()
    username = (data.get("username") or "").strip()
    conn = _conn()
    cur = conn.cursor()
    if not _user_exists(cur, username):
        conn.close()
        return jsonify({"error": "Unknown user"}), 404
    cur.execute("INSERT OR IGNORE INTO notification_settings (username) VALUES (?)", (username,))
    if "enabled" in data:
        cur.execute("UPDATE notification_settings SET enabled = ? WHERE username = ?",
                    (1 if data["enabled"] else 0, username))
    if "push_enabled" in data:
        cur.execute("UPDATE notification_settings SET push_enabled = ? WHERE username = ?",
                    (1 if data["push_enabled"] else 0, username))
        if data["push_enabled"]:
            cur.execute("SELECT push_topic FROM notification_settings WHERE username = ?", (username,))
            if not cur.fetchone()[0]:
                # Random, hard-to-guess topic. Anyone who knows it can read your pushes.
                cur.execute("UPDATE notification_settings SET push_topic = ? WHERE username = ?",
                            ("civicpulse-" + secrets.token_urlsafe(9), username))
    conn.commit()
    result = _settings_dict(cur, username)
    conn.close()
    return jsonify(result)


@notifications_bp.route("/api/notifications/test", methods=["POST"])
def send_test():
    username = (_body().get("username") or "").strip()
    conn = _conn()
    cur = conn.cursor()
    if not _user_exists(cur, username):
        conn.close()
        return jsonify({"error": "Unknown user"}), 404
    settings = _settings_dict(cur, username)
    if not settings["enabled"]:
        conn.close()
        return jsonify({"error": "Notifications are disabled"}), 400
    cur.execute(
        "INSERT INTO notifications (username, type, title, message) VALUES (?, 'test', ?, ?)",
        (username, "Test notification", "If you can read this, CivicPulse notifications are working."))
    conn.commit()
    conn.close()
    pushed = False
    if settings["push_enabled"] and settings["push_topic"]:
        pushed = send_push(settings["push_topic"], "Test notification",
                           "If you can read this, CivicPulse notifications are working.")
    return jsonify({"ok": True, "pushed": pushed})


# ---------------- following petitions ----------------
@notifications_bp.route("/api/follow")
def list_follows():
    username = request.args.get("username", "").strip()
    conn = _conn()
    cur = conn.cursor()
    cur.execute("SELECT petition_id FROM followed_petitions WHERE username = ?", (username,))
    ids = [r[0] for r in cur.fetchall()]
    conn.close()
    return jsonify(ids)


@notifications_bp.route("/api/follow/toggle", methods=["POST"])
def toggle_follow():
    data = _body()
    username = (data.get("username") or "").strip()
    pid = data.get("petition_id")
    conn = _conn()
    cur = conn.cursor()
    if not _user_exists(cur, username) or not pid:
        conn.close()
        return jsonify({"error": "Bad request"}), 400
    cur.execute("SELECT 1 FROM followed_petitions WHERE username = ? AND petition_id = ?", (username, pid))
    if cur.fetchone():
        cur.execute("DELETE FROM followed_petitions WHERE username = ? AND petition_id = ?", (username, pid))
        following = False
    else:
        cur.execute("INSERT INTO followed_petitions (username, petition_id) VALUES (?, ?)", (username, pid))
        following = True
    conn.commit()
    conn.close()
    return jsonify({"following": following})