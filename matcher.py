from geopy.distance import geodesic
import database as db

def find_nearest_receivers(hotel_lat, hotel_lng, max_distance_km=20):
    """Find all receivers within max_distance_km of the hotel."""
    receivers = db.get_all_receivers()
    nearby = []
    for r in receivers:
        if r["latitude"] and r["longitude"]:
            dist = geodesic((hotel_lat, hotel_lng), (r["latitude"], r["longitude"])).km
            if dist <= max_distance_km:
                nearby.append({"receiver": dict(r), "distance_km": round(dist, 2)})
    nearby.sort(key=lambda x: x["distance_km"])
    return nearby

def match_listing_to_receivers(listing_id):
    """Given a food listing, return sorted list of nearby receivers."""
    listing = db.get_listing_by_id(listing_id)
    if not listing:
        return []
    hotel = db.get_hotel_by_email(listing["hotel_email"])
    if not hotel or not hotel["latitude"]:
        return db.get_all_receivers()  # fallback: return all
    return find_nearest_receivers(hotel["latitude"], hotel["longitude"])
