import datetime
import threading
from flask import Blueprint, jsonify, request
from modules.notifications import _conn, _user_exists, send_push, init_notification_tables

parties_bp = Blueprint("parties", __name__)

FMT = "%Y-%m-%d %H:%M:%S"                          # all times are stored as UTC text
LISTED_AFTER_START = datetime.timedelta(hours=2)    # keep a party visible for 2h after it starts


def _now():
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None)


def _parse_client_time(value):
    dt = datetime.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if dt.tzinfo is not None:
        dt = dt.astimezone(datetime.timezone.utc).replace(tzinfo=None)
    return dt


def init_party_tables():
    init_notification_tables()  # parties write into the notifications table
    conn = _conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS signing_parties (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            petition_id TEXT NOT NULL,
            organizer TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            location TEXT NOT NULL,
            starts_at DATETIME NOT NULL,
            status TEXT DEFAULT 'active',
            reminded_24h INTEGER DEFAULT 0,
            reminded_1h INTEGER DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS party_participants (
            party_id INTEGER NOT NULL,
            username TEXT NOT NULL,
            joined_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (party_id, username)
        )
    """)
    conn.commit()
    conn.close()


# ---------------- notifying participants ----------------
def _notify(cur, usernames, title, message, petition_id, dedupe_key=None):
    """In-app notifications for users who haven't turned notifications off. Returns who got one."""
    usernames = list(usernames)
    if not usernames:
        return []
    marks = ",".join("?" * len(usernames))
    cur.execute(f"SELECT username FROM notification_settings WHERE enabled = 0 AND username IN ({marks})", usernames)
    muted = {r[0] for r in cur.fetchall()}
    recipients = []
    for u in usernames:
        if u in muted:
            continue
        cur.execute(
            "INSERT OR IGNORE INTO notifications (username, type, title, message, petition_id, dedupe_key) "
            "VALUES (?, 'party', ?, ?, ?, ?)", (u, title, message, petition_id, dedupe_key))
        if cur.rowcount == 1:
            recipients.append(u)
    return recipients


def _push_jobs(cur, recipients, title, message, click_url):
    if not recipients:
        return []
    marks = ",".join("?" * len(recipients))
    cur.execute(
        "SELECT push_topic FROM notification_settings WHERE enabled = 1 AND push_enabled = 1 "
        f"AND push_topic IS NOT NULL AND username IN ({marks})", recipients)
    return [(r[0], title, message, click_url) for r in cur.fetchall()]


def _send_in_background(jobs):
    """Phone pushes run in a thread so a slow network never delays the page."""
    if not jobs:
        return

    def run():
        for topic, title, message, url in jobs:
            send_push(topic, title, message, url)

    threading.Thread(target=run, daemon=True).start()


# ---------------- helpers ----------------
def _body():
    return request.get_json(silent=True) or {}


def _error(message, code):
    return jsonify({"error": message}), code


def _clean(data, require_all):
    fields = {}
    limits = {"title": 120, "location": 200, "description": 1000}
    for key, limit in limits.items():
        if key in data or (require_all and key != "description"):
            val = (data.get(key) or "").strip()
            if key != "description" and not val:
                return None, f"{key.capitalize()} is required."
            if len(val) > limit:
                return None, f"{key.capitalize()} is too long (max {limit} characters)."
            fields[key] = val
    if "starts_at" in data or require_all:
        try:
            start = _parse_client_time(data.get("starts_at"))
        except Exception:
            return None, "Please choose a valid date and time."
        if start <= _now():
            return None, "The date and time must be in the future."
        fields["starts_at"] = start
    return fields, None


def _reminder_flags(start):
    """Mark reminders that are already 'in the past' as sent, so nobody gets a pointless one."""
    delta = start - _now()
    return (1 if delta <= datetime.timedelta(hours=24) else 0,
            1 if delta <= datetime.timedelta(hours=1) else 0)


_PARTY_SQL = """
    SELECT sp.id, sp.petition_id, p.title, p.url, sp.title, sp.description, sp.location,
           sp.starts_at, sp.organizer, sp.status,
           (SELECT COUNT(*) FROM party_participants pp WHERE pp.party_id = sp.id),
           EXISTS (SELECT 1 FROM party_participants pp WHERE pp.party_id = sp.id AND pp.username = ?)
    FROM signing_parties sp LEFT JOIN petitions p ON p.id = sp.petition_id
"""


def _row_to_dict(r, username):
    return {"id": r[0], "petition_id": r[1], "petition_title": r[2], "petition_url": r[3],
            "title": r[4], "description": r[5] or "", "location": r[6], "starts_at": r[7],
            "organizer": r[8], "status": r[9], "participant_count": r[10],
            "joined": bool(r[11]), "is_organizer": r[8] == username}


def _get_party(cur, party_id, username):
    cur.execute(_PARTY_SQL + " WHERE sp.id = ?", (username, party_id))
    row = cur.fetchone()
    return _row_to_dict(row, username) if row else None


# ---------------- routes ----------------
@parties_bp.route("/api/parties")
def list_parties():
    username = request.args.get("username", "").strip()
    petition_id = request.args.get("petition_id")
    mine = request.args.get("mine") == "1"
    cutoff = (_now() - LISTED_AFTER_START).strftime(FMT)
    where, params = ["sp.status = 'active'", "sp.starts_at >= ?"], [username, cutoff]
    if petition_id:
        where.append("sp.petition_id = ?")
        params.append(petition_id)
    if mine:
        where.append("EXISTS (SELECT 1 FROM party_participants x WHERE x.party_id = sp.id AND x.username = ?)")
        params.append(username)
    conn = _conn()
    cur = conn.cursor()
    cur.execute(_PARTY_SQL + " WHERE " + " AND ".join(where) + " ORDER BY sp.starts_at ASC LIMIT 100", params)
    result = [_row_to_dict(r, username) for r in cur.fetchall()]
    conn.close()
    return jsonify(result)


@parties_bp.route("/api/parties", methods=["POST"])
def create_party():
    data = _body()
    username = (data.get("username") or "").strip()
    petition_id = data.get("petition_id")
    fields, error = _clean(data, require_all=True)
    if error:
        return _error(error, 400)
    conn = _conn()
    cur = conn.cursor()
    if not _user_exists(cur, username):
        conn.close()
        return _error("Unknown user", 404)
    cur.execute("SELECT 1 FROM petitions WHERE id = ?", (petition_id,))
    if not cur.fetchone():
        conn.close()
        return _error("Please choose a petition.", 400)
    r24, r1 = _reminder_flags(fields["starts_at"])
    cur.execute(
        "INSERT INTO signing_parties (petition_id, organizer, title, description, location, starts_at, "
        "reminded_24h, reminded_1h) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (petition_id, username, fields["title"], fields.get("description", ""), fields["location"],
         fields["starts_at"].strftime(FMT), r24, r1))
    party_id = cur.lastrowid
    cur.execute("INSERT INTO party_participants (party_id, username) VALUES (?, ?)", (party_id, username))
    result = _get_party(cur, party_id, username)
    conn.commit()
    conn.close()
    return jsonify(result), 201


@parties_bp.route("/api/parties/<int:party_id>/join", methods=["POST"])
def join_party(party_id):
    username = (_body().get("username") or "").strip()
    conn = _conn()
    cur = conn.cursor()
    if not _user_exists(cur, username):
        conn.close()
        return _error("Unknown user", 404)
    party = _get_party(cur, party_id, username)
    if not party or party["status"] != "active":
        conn.close()
        return _error("This signing party is no longer available.", 404)
    if datetime.datetime.strptime(party["starts_at"], FMT) <= _now():
        conn.close()
        return _error("This signing party has already started.", 400)
    cur.execute("INSERT OR IGNORE INTO party_participants (party_id, username) VALUES (?, ?)", (party_id, username))
    jobs = []
    if cur.rowcount == 1 and party["organizer"] != username:
        message = f'{username} joined your signing party "{party["title"]}".'
        recipients = _notify(cur, [party["organizer"]], "New participant", message,
                             party["petition_id"], f"party-join:{party_id}:{username}")
        jobs = _push_jobs(cur, recipients, "New participant", message, party["petition_url"])
    result = _get_party(cur, party_id, username)
    conn.commit()
    conn.close()
    _send_in_background(jobs)
    return jsonify(result)


@parties_bp.route("/api/parties/<int:party_id>/leave", methods=["POST"])
def leave_party(party_id):
    username = (_body().get("username") or "").strip()
    conn = _conn()
    cur = conn.cursor()
    party = _get_party(cur, party_id, username)
    if not party:
        conn.close()
        return _error("This signing party is no longer available.", 404)
    if party["organizer"] == username:
        conn.close()
        return _error("Organizers can’t leave their own party. Cancel it instead.", 400)
    cur.execute("DELETE FROM party_participants WHERE party_id = ? AND username = ?", (party_id, username))
    result = _get_party(cur, party_id, username)
    conn.commit()
    conn.close()
    return jsonify(result)


@parties_bp.route("/api/parties/<int:party_id>", methods=["PUT"])
def update_party(party_id):
    data = _body()
    username = (data.get("username") or "").strip()
    conn = _conn()
    cur = conn.cursor()
    party = _get_party(cur, party_id, username)
    if not party or party["status"] != "active":
        conn.close()
        return _error("This signing party is no longer available.", 404)
    if party["organizer"] != username:
        conn.close()
        return _error("Only the organizer can edit this party.", 403)
    fields, error = _clean(data, require_all=False)
    if error or not fields:
        conn.close()
        return _error(error or "Nothing to update.", 400)
    sets, params = [], []
    for key in ("title", "description", "location"):       # fixed column names only
        if key in fields:
            sets.append(f"{key} = ?")
            params.append(fields[key])
    if "starts_at" in fields:
        r24, r1 = _reminder_flags(fields["starts_at"])
        sets += ["starts_at = ?", "reminded_24h = ?", "reminded_1h = ?"]
        params += [fields["starts_at"].strftime(FMT), r24, r1]
    cur.execute(f"UPDATE signing_parties SET {', '.join(sets)} WHERE id = ?", params + [party_id])
    cur.execute("SELECT username FROM party_participants WHERE party_id = ? AND username != ?", (party_id, username))
    others = [r[0] for r in cur.fetchall()]
    message = f'The organizer updated "{fields.get("title", party["title"])}". Open Signing Parties to see the new details.'
    recipients = _notify(cur, others, "Signing party updated", message, party["petition_id"])
    jobs = _push_jobs(cur, recipients, "Signing party updated", message, party["petition_url"])
    result = _get_party(cur, party_id, username)
    conn.commit()
    conn.close()
    _send_in_background(jobs)
    return jsonify(result)


@parties_bp.route("/api/parties/<int:party_id>/cancel", methods=["POST"])
def cancel_party(party_id):
    username = (_body().get("username") or "").strip()
    conn = _conn()
    cur = conn.cursor()
    party = _get_party(cur, party_id, username)
    if not party or party["status"] != "active":
        conn.close()
        return _error("This signing party is no longer available.", 404)
    if party["organizer"] != username:
        conn.close()
        return _error("Only the organizer can cancel this party.", 403)
    cur.execute("UPDATE signing_parties SET status = 'cancelled' WHERE id = ?", (party_id,))
    cur.execute("SELECT username FROM party_participants WHERE party_id = ? AND username != ?", (party_id, username))
    others = [r[0] for r in cur.fetchall()]
    message = f'"{party["title"]}" was cancelled by the organizer.'
    recipients = _notify(cur, others, "Signing party cancelled", message, party["petition_id"])
    jobs = _push_jobs(cur, recipients, "Signing party cancelled", message, party["petition_url"])
    conn.commit()
    conn.close()
    _send_in_background(jobs)
    return jsonify({"ok": True})


# ---------------- reminders (run by the scheduler, see api.py) ----------------
def _human_delta(delta):
    minutes = max(1, int(delta.total_seconds() // 60))
    if minutes < 90:
        return f"in about {minutes} minutes"
    return f"in about {round(minutes / 60)} hours"


def generate_party_reminders():
    """Call every minute. Never raises."""
    try:
        _reminders()
    except Exception as e:
        print(f"Party reminder error: {e}")


def _reminders():
    conn = _conn()
    cur = conn.cursor()
    now = _now()
    cur.execute(
        "SELECT sp.id, sp.petition_id, sp.title, sp.location, sp.starts_at, sp.reminded_24h, sp.reminded_1h, p.url "
        "FROM signing_parties sp LEFT JOIN petitions p ON p.id = sp.petition_id "
        "WHERE sp.status = 'active' AND sp.starts_at > ?", (now.strftime(FMT),))
    jobs = []
    for party_id, petition_id, title, location, starts_at, r24, r1, url in cur.fetchall():
        delta = datetime.datetime.strptime(starts_at, FMT) - now
        if delta <= datetime.timedelta(hours=1) and not r1:
            kind = "1h"
        elif delta <= datetime.timedelta(hours=24) and not r24:
            kind = "24h"
        else:
            continue
        cur.execute("SELECT username FROM party_participants WHERE party_id = ?", (party_id,))
        everyone = [r[0] for r in cur.fetchall()]
        message = f'"{title}" starts {_human_delta(delta)} at {location}.'
        recipients = _notify(cur, everyone, "Signing party reminder", message, petition_id,
                             f"party-reminder-{kind}:{party_id}:{starts_at}")
        jobs += _push_jobs(cur, recipients, "Signing party reminder", message, url)
        if kind == "1h":
            cur.execute("UPDATE signing_parties SET reminded_24h = 1, reminded_1h = 1 WHERE id = ?", (party_id,))
        else:
            cur.execute("UPDATE signing_parties SET reminded_24h = 1 WHERE id = ?", (party_id,))
    conn.commit()
    conn.close()
    _send_in_background(jobs)
