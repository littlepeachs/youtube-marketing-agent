import sqlite3
from config import DB_PATH


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sent_videos (
            video_id TEXT PRIMARY KEY,
            platform TEXT NOT NULL,
            title TEXT,
            sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def is_sent(video_id: str) -> bool:
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT 1 FROM sent_videos WHERE video_id = ?", (video_id,)
    ).fetchone()
    conn.close()
    return row is not None


def mark_sent(video_id: str, platform: str, title: str):
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT OR IGNORE INTO sent_videos (video_id, platform, title) VALUES (?, ?, ?)",
        (video_id, platform, title),
    )
    conn.commit()
    conn.close()
