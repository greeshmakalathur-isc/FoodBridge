import sqlite3
from datetime import datetime, timedelta
import random

DB_NAME = "foodbridge.db"

def get_conn():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def seed():
    conn = get_conn()

    hotels = [
        ("Grand Palace Hotel",    "MG Road, Abids",         "Hyderabad", "9876543210", "grandpalace@gmail.com",    17.3850, 78.4867),
        ("Hotel Tirupati Deluxe", "Car Street, Balaji Nagar","Tirupati",  "9845123456", "tirupatideluxe@gmail.com", 13.6288, 79.4192),
        ("Minerva Grand",         "Somajiguda",              "Hyderabad", "9812345678", "minervagrand@gmail.com",   17.4239, 78.4738),
        ("Hotel Brindavan",       "Gandhi Road",             "Vijayawada","9823456789", "brindavan@gmail.com",      16.5062, 80.6480),
        ("The Residency",         "Anna Salai",              "Chennai",   "9834567890", "residency@gmail.com",      13.0827, 80.2707),
    ]
    for h in hotels:
        try:
            conn.execute("INSERT INTO hotels (name,address,city,phone,email,latitude,longitude) VALUES (?,?,?,?,?,?,?)", h)
        except: pass

    receivers = [
        ("Asha Old Age Home",      "Old Age Home",      "Dilsukhnagar", "Hyderabad", "9700112233", "ashaoldage@gmail.com",    17.3688, 78.5247),
        ("Hope Shelter NGO",       "NGO",               "Kukatpally",   "Hyderabad", "9700223344", "hopeshelter@gmail.com",   17.4849, 78.3996),
        ("Tirupati Seva Trust",    "NGO",               "Alipiri Road", "Tirupati",  "9700334455", "tirupatiseva@gmail.com",  13.6350, 79.4100),
        ("Rainbow Orphanage",      "Orphanage",         "Banjara Hills","Hyderabad", "9700445566", "rainboworphan@gmail.com", 17.4126, 78.4480),
        ("Anna Community Kitchen", "Community Kitchen", "Anna Nagar",   "Chennai",   "9700556677", "annakitchen@gmail.com",   13.0900, 80.2100),
        ("Vijayawada Food Bank",   "Food Bank",         "Governorpet",  "Vijayawada","9700667788", "vjafoodbank@gmail.com",   16.5100, 80.6200),
    ]
    for r in receivers:
        try:
            conn.execute("INSERT INTO receivers (name,type,address,city,phone,email,latitude,longitude) VALUES (?,?,?,?,?,?,?,?)", r)
        except: pass

    conn.commit()

    hotel_ids    = [r[0] for r in conn.execute("SELECT id FROM hotels").fetchall()]
    receiver_ids = [r[0] for r in conn.execute("SELECT id FROM receivers").fetchall()]

    food_items = [
        ("Chicken Biryani",       "Non-Veg", 12.5, 42),
        ("Veg Pulao",             "Veg",      8.0, 27),
        ("Dal Rice",              "Veg",      6.0, 20),
        ("Chapati & Sabzi",       "Veg",      5.5, 18),
        ("Mutton Curry",          "Non-Veg",  7.0, 23),
        ("Idli Sambar",           "Veg",      4.0, 16),
        ("Gulab Jamun",           "Sweets",   3.0, 30),
        ("Mixed Snacks",          "Snacks",   2.5, 10),
        ("Paneer Butter Masala",  "Veg",      9.0, 30),
        ("Sambar Rice",           "Veg",     11.0, 37),
        ("Veg Biryani",           "Veg",     13.0, 43),
        ("Fruit Salad",           "Vegan",    2.0, 12),
    ]

    now = datetime.now()

    for i in range(20):
        food     = random.choice(food_items)
        hotel_id = random.choice(hotel_ids)
        days_ago   = random.randint(1, 30)
        listed_at  = (now - timedelta(days=days_ago, hours=random.randint(1,8))).strftime("%Y-%m-%d %H:%M:%S")
        expires_at = (now - timedelta(days=days_ago) + timedelta(hours=4)).strftime("%Y-%m-%d %H:%M:%S")
        conn.execute("""
            INSERT INTO food_listings
            (hotel_id,food_name,food_type,quantity_kg,serves_people,description,listed_at,expires_at,status)
            VALUES (?,?,?,?,?,?,?,?,'claimed')
        """, (hotel_id, food[0], food[1], food[2], food[3], "Fresh leftover from today's event.", listed_at, expires_at))

    conn.commit()

    listing_ids = [r[0] for r in conn.execute("SELECT id FROM food_listings WHERE status='claimed'").fetchall()]
    used = set()
    for lid in listing_ids:
        if lid not in used:
            used.add(lid)
            rid       = random.choice(receiver_ids)
            days_ago  = random.randint(1, 30)
            claimed_at= (now - timedelta(days=days_ago)).strftime("%Y-%m-%d %H:%M:%S")
            try:
                conn.execute(
                    "INSERT INTO claims (listing_id,receiver_id,claimed_at,delivery_status) VALUES (?,?,?,'delivered')",
                    (lid, rid, claimed_at)
                )
            except: pass

    conn.commit()

    for i in range(5):
        food       = random.choice(food_items)
        hotel_id   = random.choice(hotel_ids)
        listed_at  = now.strftime("%Y-%m-%d %H:%M:%S")
        expires_at = (now + timedelta(hours=random.randint(2,6))).strftime("%Y-%m-%d %H:%M:%S")
        conn.execute("""
            INSERT INTO food_listings
            (hotel_id,food_name,food_type,quantity_kg,serves_people,description,listed_at,expires_at,status)
            VALUES (?,?,?,?,?,?,?,?,'available')
        """, (hotel_id, food[0], food[1], food[2], food[3], "Available for pickup now!", listed_at, expires_at))

    conn.commit()
    conn.close()
    print("Seed data inserted!")
    print("5 hotels | 6 NGOs | 20 past rescues | 5 live listings")

if __name__ == "__main__":
    seed()
