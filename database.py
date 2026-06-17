import sqlite3
from datetime import datetime

DB_NAME = "foodbridge.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS hotels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            address TEXT NOT NULL,
            city TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            latitude REAL,
            longitude REAL,
            registered_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS receivers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            type TEXT NOT NULL,
            address TEXT NOT NULL,
            city TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            latitude REAL,
            longitude REAL,
            registered_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS food_listings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            hotel_id INTEGER NOT NULL,
            food_name TEXT NOT NULL,
            food_type TEXT NOT NULL,
            quantity_kg REAL NOT NULL,
            serves_people INTEGER NOT NULL,
            description TEXT,
            listed_at TEXT DEFAULT CURRENT_TIMESTAMP,
            expires_at TEXT NOT NULL,
            status TEXT DEFAULT 'available',
            FOREIGN KEY (hotel_id) REFERENCES hotels(id)
        );
        CREATE TABLE IF NOT EXISTS claims (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            listing_id INTEGER NOT NULL,
            receiver_id INTEGER NOT NULL,
            claimed_at TEXT DEFAULT CURRENT_TIMESTAMP,
            delivery_status TEXT DEFAULT 'pending',
            FOREIGN KEY (listing_id) REFERENCES food_listings(id),
            FOREIGN KEY (receiver_id) REFERENCES receivers(id)
        );
    """)
    conn.commit()
    conn.close()

def register_hotel(name, address, city, phone, email, lat=None, lng=None):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO hotels (name, address, city, phone, email, latitude, longitude) VALUES (?,?,?,?,?,?,?)",
            (name, address, city, phone, email, lat, lng)
        )
        conn.commit()
        return True, "Hotel registered successfully!"
    except sqlite3.IntegrityError:
        return False, "This email is already registered."
    finally:
        conn.close()

def get_hotel_by_email(email):
    conn = get_connection()
    hotel = conn.execute("SELECT * FROM hotels WHERE email = ?", (email,)).fetchone()
    conn.close()
    return hotel

def get_all_hotels():
    conn = get_connection()
    hotels = conn.execute("SELECT * FROM hotels ORDER BY registered_at DESC").fetchall()
    conn.close()
    return hotels

def add_food_listing(hotel_id, food_name, food_type, quantity_kg, serves_people, description, expires_at):
    conn = get_connection()
    conn.execute(
        """INSERT INTO food_listings
           (hotel_id, food_name, food_type, quantity_kg, serves_people, description, expires_at)
           VALUES (?,?,?,?,?,?,?)""",
        (hotel_id, food_name, food_type, quantity_kg, serves_people, description, expires_at)
    )
    conn.commit()
    conn.close()

def get_available_listings():
    conn = get_connection()
    listings = conn.execute("""
        SELECT fl.*, h.name as hotel_name, h.city, h.address, h.phone as hotel_phone
        FROM food_listings fl
        JOIN hotels h ON fl.hotel_id = h.id
        WHERE fl.status = 'available'
        ORDER BY fl.listed_at DESC
    """).fetchall()
    conn.close()
    return listings

def get_listings_by_hotel(hotel_id):
    conn = get_connection()
    listings = conn.execute(
        "SELECT * FROM food_listings WHERE hotel_id = ? ORDER BY listed_at DESC",
        (hotel_id,)
    ).fetchall()
    conn.close()
    return listings

def get_listing_by_id(listing_id):
    conn = get_connection()
    listing = conn.execute("""
        SELECT fl.*, h.name as hotel_name, h.city, h.address, h.email as hotel_email
        FROM food_listings fl
        JOIN hotels h ON fl.hotel_id = h.id
        WHERE fl.id = ?
    """, (listing_id,)).fetchone()
    conn.close()
    return listing

def mark_listing_claimed(listing_id):
    conn = get_connection()
    conn.execute("UPDATE food_listings SET status = 'claimed' WHERE id = ?", (listing_id,))
    conn.commit()
    conn.close()

def register_receiver(name, rtype, address, city, phone, email, lat=None, lng=None):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO receivers (name, type, address, city, phone, email, latitude, longitude) VALUES (?,?,?,?,?,?,?,?)",
            (name, rtype, address, city, phone, email, lat, lng)
        )
        conn.commit()
        return True, "Receiver registered successfully!"
    except sqlite3.IntegrityError:
        return False, "This email is already registered."
    finally:
        conn.close()

def get_receiver_by_email(email):
    conn = get_connection()
    receiver = conn.execute("SELECT * FROM receivers WHERE email = ?", (email,)).fetchone()
    conn.close()
    return receiver

def get_all_receivers():
    conn = get_connection()
    receivers = conn.execute("SELECT * FROM receivers ORDER BY registered_at DESC").fetchall()
    conn.close()
    return receivers

def create_claim(listing_id, receiver_id):
    conn = get_connection()
    existing = conn.execute("SELECT * FROM claims WHERE listing_id = ?", (listing_id,)).fetchone()
    if existing:
        conn.close()
        return False, "This listing has already been claimed."
    conn.execute("INSERT INTO claims (listing_id, receiver_id) VALUES (?,?)", (listing_id, receiver_id))
    conn.commit()
    conn.close()
    mark_listing_claimed(listing_id)
    return True, "Food claimed successfully!"

def get_claims_by_receiver(receiver_id):
    conn = get_connection()
    claims = conn.execute("""
        SELECT c.*, fl.food_name, fl.quantity_kg, fl.serves_people,
               fl.food_type, h.name as hotel_name, h.address as hotel_address, h.phone as hotel_phone
        FROM claims c
        JOIN food_listings fl ON c.listing_id = fl.id
        JOIN hotels h ON fl.hotel_id = h.id
        WHERE c.receiver_id = ?
        ORDER BY c.claimed_at DESC
    """, (receiver_id,)).fetchall()
    conn.close()
    return claims

def get_dashboard_stats():
    conn = get_connection()
    total_food_kg = conn.execute("SELECT COALESCE(SUM(quantity_kg),0) FROM food_listings WHERE status='claimed'").fetchone()[0]
    total_people_fed = conn.execute("SELECT COALESCE(SUM(serves_people),0) FROM food_listings WHERE status='claimed'").fetchone()[0]
    total_listings = conn.execute("SELECT COUNT(*) FROM food_listings").fetchone()[0]
    total_claimed = conn.execute("SELECT COUNT(*) FROM food_listings WHERE status='claimed'").fetchone()[0]
    total_hotels = conn.execute("SELECT COUNT(*) FROM hotels").fetchone()[0]
    total_receivers = conn.execute("SELECT COUNT(*) FROM receivers").fetchone()[0]
    food_type_data = conn.execute("""
        SELECT food_type, COUNT(*) as count, SUM(quantity_kg) as total_kg
        FROM food_listings WHERE status='claimed' GROUP BY food_type
    """).fetchall()
    top_hotels = conn.execute("""
        SELECT h.name, COUNT(fl.id) as donations, SUM(fl.quantity_kg) as total_kg
        FROM hotels h JOIN food_listings fl ON h.id = fl.hotel_id
        WHERE fl.status='claimed' GROUP BY h.id ORDER BY donations DESC LIMIT 5
    """).fetchall()
    recent_claims = conn.execute("""
        SELECT c.claimed_at, fl.food_name, fl.quantity_kg, fl.serves_people,
               h.name as hotel_name, r.name as receiver_name
        FROM claims c
        JOIN food_listings fl ON c.listing_id = fl.id
        JOIN hotels h ON fl.hotel_id = h.id
        JOIN receivers r ON c.receiver_id = r.id
        ORDER BY c.claimed_at DESC LIMIT 10
    """).fetchall()
    conn.close()
    return {
        "total_food_kg": round(total_food_kg, 2),
        "total_people_fed": total_people_fed,
        "total_listings": total_listings,
        "total_claimed": total_claimed,
        "total_hotels": total_hotels,
        "total_receivers": total_receivers,
        "food_type_data": food_type_data,
        "top_hotels": top_hotels,
        "recent_claims": recent_claims,
    }
