"""
User location store using SQLite — persists user GPS data across sessions
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "users.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_locations (
            user_id TEXT PRIMARY KEY,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            city_name TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def save_location(user_id: str, lat: float, lon: float, city_name: str = "Your Location"):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        INSERT INTO user_locations (user_id, latitude, longitude, city_name, updated_at)
        VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(user_id) DO UPDATE SET
            latitude=excluded.latitude,
            longitude=excluded.longitude,
            city_name=excluded.city_name,
            updated_at=CURRENT_TIMESTAMP
    """, (str(user_id), lat, lon, city_name))
    conn.commit()
    conn.close()

def get_location(user_id: str):
    """Returns (lat, lon, city_name) or None if not found"""
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT latitude, longitude, city_name FROM user_locations WHERE user_id = ?",
        (str(user_id),)
    ).fetchone()
    conn.close()
    return row  # (lat, lon, city_name) or None

def get_all_users():
    """Returns all users with stored locations for scheduled jobs"""
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute("SELECT user_id, latitude, longitude, city_name FROM user_locations").fetchall()
    conn.close()
    return rows  # list of (user_id, lat, lon, city_name)

# Initialize on import
init_db()
