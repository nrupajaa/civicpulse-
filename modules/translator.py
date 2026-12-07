import time
from deep_translator import GoogleTranslator, MyMemoryTranslator
from db import get_connection

# Optional: put a real email here. MyMemory then allows a much bigger free daily quota.
MYMEMORY_EMAIL = None

LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "kn": "Kannada",
    "ta": "Tamil",
    "te": "Telugu",
    "ml": "Malayalam",
    "bn": "Bengali",
    "mr": "Marathi",
    "gu": "Gujarati",
    "pa": "Punjabi",
    "or": "Odia",
    "ur": "Urdu",
}

# MyMemory uses region codes (Tamil is ta-IN, Urdu is ur-PK)
MYMEMORY_CODES = {
    "hi": "hi-IN", "kn": "kn-IN", "ta": "ta-IN", "te": "te-IN",
    "ml": "ml-IN", "bn": "bn-IN", "mr": "mr-IN", "gu": "gu-IN",
    "pa": "pa-IN", "or": "or-IN", "ur": "ur-PK",
}


class RateLimited(Exception):
    pass


def init_translation_table():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS translations (
            petition_id TEXT,
            lang TEXT,
            title TEXT,
            PRIMARY KEY (petition_id, lang)
        )
    """)
    conn.commit()
    conn.close()


def _is_limit_error(e):
    msg = str(e).lower()
    return "too many requests" in msg or "429" in msg


# ---------- Google: many titles in one request (fast, but easily throttled) ----------
def _google_batch(titles, lang):
    joined = "\n".join(t.replace("\n", " ") for t in titles)
    try:
        out = GoogleTranslator(source="auto", target=lang).translate(joined)
    except Exception as e:
        if _is_limit_error(e):
            raise RateLimited("google")
        print(f"Google error ({lang}): {e}")
        return None
    parts = (out or "").split("\n")
    return parts if len(parts) == len(titles) else None  # None = line count got mixed up


# ---------- MyMemory: one title per request (500 character limit per request) ----------
def _mymemory_one(text, lang):
    kwargs = {"email": MYMEMORY_EMAIL} if MYMEMORY_EMAIL else {}
    try:
        out = MyMemoryTranslator(source="english", target=MYMEMORY_CODES[lang], **kwargs).translate(text[:450])
    except Exception as e:
        if _is_limit_error(e):
            raise RateLimited("mymemory")
        print(f"MyMemory error ({lang}): {e}")
        return None
    # When the daily quota is used up, MyMemory returns a normal 200 response
    # with a warning sentence instead of a translation. Never cache that.
    if out and "MYMEMORY WARNING" in out.upper():
        raise RateLimited("mymemory")
    return out


def _mymemory_many(titles, lang):
    results = []
    for i, t in enumerate(titles):
        try:
            results.append(_mymemory_one(t, lang))
        except RateLimited:
            return results + [None] * (len(titles) - i), True
        time.sleep(0.4)
    return results, False


def translate_text(text, lang):
    """Single-text helper. Tries Google first, then MyMemory. Returns the original if both fail."""
    if not text or lang == "en":
        return text
    try:
        res = _google_batch([text], lang)
        if res and res[0].strip():
            return res[0].strip()
    except RateLimited:
        pass
    try:
        return _mymemory_one(text, lang) or text
    except RateLimited:
        return text


def _make_chunks(items, max_items=10, max_chars=450):
    chunk, chars = [], 0
    for item in items:
        if chunk and (len(chunk) >= max_items or chars + len(item[1]) > max_chars):
            yield chunk
            chunk, chars = [], 0
        chunk.append(item)
        chars += len(item[1])
    if chunk:
        yield chunk


def get_translated_titles(lang):
    """Returns {petition_id: translated_title}. Only translates what isn't cached yet."""
    if lang == "en" or lang not in LANGUAGES:
        return {}

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, title FROM petitions")
    petitions = cur.fetchall()
    cur.execute("SELECT petition_id, title FROM translations WHERE lang = ?", (lang,))
    cached = {pid: title for pid, title in cur.fetchall()}
    conn.close()

    missing = [(pid, title) for pid, title in petitions if pid not in cached and title]
    new_rows = []
    google_ok, mymemory_ok = True, True

    for chunk in _make_chunks(missing):
        originals = [t for _, t in chunk]
        results = None

        if google_ok:
            try:
                results = _google_batch(originals, lang)
            except RateLimited:
                google_ok = False
                print("Google is throttling this IP. Switching to MyMemory.")

        if results is None and mymemory_ok:
            results, hit_limit = _mymemory_many(originals, lang)
            if hit_limit:
                mymemory_ok = False
                print("MyMemory daily quota reached.")

        if results:
            for (pid, original), translated in zip(chunk, results):
                if translated and translated.strip() and translated.strip() != original:
                    cached[pid] = translated.strip()
                    new_rows.append((pid, lang, translated.strip()))

        if not google_ok and not mymemory_ok:
            print("Both services are limiting you right now. Returning what is cached so far.")
            break
        if google_ok:
            time.sleep(2)

    if new_rows:
        conn = get_connection()
        cur = conn.cursor()
        cur.executemany(
            "INSERT OR REPLACE INTO translations (petition_id, lang, title) VALUES (?, ?, ?)",
            new_rows,
        )
        conn.commit()
        conn.close()

    return cached