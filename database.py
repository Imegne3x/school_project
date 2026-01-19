import sqlite3

conn = sqlite3.connect("tracks.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS tracks (
    user_id INTEGER,
    track TEXT,
    last_event TEXT,
    last_moment TEXT,
    PRIMARY KEY (user_id, track)
)
""")

conn.commit()


def get_tracks():
    cursor.execute("SELECT user_id, track, last_event FROM tracks")
    return cursor.fetchall()


def save_track(user_id, track, event, moment):
    cursor.execute("""
    INSERT OR REPLACE INTO tracks (user_id, track, last_event, last_moment)
    VALUES (?, ?, ?, ?)
    """, (user_id, track, event, moment))
    conn.commit()
