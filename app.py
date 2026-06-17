from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import database as db
import notifier
from datetime import datetime

app = Flask(__name__)
app.secret_key = "foodbridge_secret_2024"

# ── INIT DB ON STARTUP ────────────────────────────────────────
db.init_db()

# ── HOME ──────────────────────────────────────────────────────
@app.route("/")
def index():
    stats = db.get_dashboard_stats()
    return render_template("index.html", stats=stats)

# ── HOTEL ROUTES ──────────────────────────────────────────────
@app.route("/hotel/register", methods=["GET", "POST"])
def hotel_register():
    if request.method == "POST":
        name    = request.form["name"]
        address = request.form["address"]
        city    = request.form["city"]
        phone   = request.form["phone"]
        email   = request.form["email"]
        lat     = request.form.get("latitude") or None
        lng     = request.form.get("longitude") or None
        success, msg = db.register_hotel(name, address, city, phone, email, lat, lng)
        if success:
            flash(msg, "success")
            return redirect(url_for("hotel_login"))
        flash(msg, "danger")
    return render_template("hotel_register.html")

@app.route("/hotel/login", methods=["GET", "POST"])
def hotel_login():
    if request.method == "POST":
        email = request.form["email"]
        hotel = db.get_hotel_by_email(email)
        if hotel:
            session["hotel_id"]   = hotel["id"]
            session["hotel_name"] = hotel["name"]
            session["role"]       = "hotel"
            return redirect(url_for("hotel_portal"))
        flash("Hotel not found. Please register first.", "danger")
    return render_template("hotel_login.html")

@app.route("/hotel/portal", methods=["GET", "POST"])
def hotel_portal():
    if session.get("role") != "hotel":
        return redirect(url_for("hotel_login"))
    if request.method == "POST":
        food_name    = request.form["food_name"]
        food_type    = request.form["food_type"]
        quantity_kg  = float(request.form["quantity_kg"])
        serves       = int(request.form["serves_people"])
        description  = request.form.get("description", "")
        expires_at   = request.form["expires_at"]
        db.add_food_listing(session["hotel_id"], food_name, food_type, quantity_kg, serves, description, expires_at)
        flash("✅ Food listed successfully! Receivers will be notified.", "success")
        return redirect(url_for("hotel_portal"))
    listings = db.get_listings_by_hotel(session["hotel_id"])
    return render_template("hotel_portal.html", listings=listings)

@app.route("/hotel/logout")
def hotel_logout():
    session.clear()
    return redirect(url_for("index"))

# ── RECEIVER ROUTES ───────────────────────────────────────────
@app.route("/receiver/register", methods=["GET", "POST"])
def receiver_register():
    if request.method == "POST":
        name    = request.form["name"]
        rtype   = request.form["type"]
        address = request.form["address"]
        city    = request.form["city"]
        phone   = request.form["phone"]
        email   = request.form["email"]
        lat     = request.form.get("latitude") or None
        lng     = request.form.get("longitude") or None
        success, msg = db.register_receiver(name, rtype, address, city, phone, email, lat, lng)
        if success:
            flash(msg, "success")
            return redirect(url_for("receiver_login"))
        flash(msg, "danger")
    return render_template("receiver_register.html")

@app.route("/receiver/login", methods=["GET", "POST"])
def receiver_login():
    if request.method == "POST":
        email    = request.form["email"]
        receiver = db.get_receiver_by_email(email)
        if receiver:
            session["receiver_id"]   = receiver["id"]
            session["receiver_name"] = receiver["name"]
            session["receiver_email"]= receiver["email"]
            session["receiver_phone"]= receiver["phone"]
            session["receiver_type"] = receiver["type"]
            session["role"]          = "receiver"
            return redirect(url_for("receiver_portal"))
        flash("Receiver not found. Please register first.", "danger")
    return render_template("receiver_login.html")

@app.route("/receiver/portal")
def receiver_portal():
    if session.get("role") != "receiver":
        return redirect(url_for("receiver_login"))
    listings = db.get_available_listings()
    my_claims = db.get_claims_by_receiver(session["receiver_id"])
    return render_template("receiver_portal.html", listings=listings, my_claims=my_claims)

@app.route("/receiver/claim/<int:listing_id>", methods=["POST"])
def claim_food(listing_id):
    if session.get("role") != "receiver":
        return redirect(url_for("receiver_login"))
    listing = db.get_listing_by_id(listing_id)
    if not listing:
        flash("Listing not found.", "danger")
        return redirect(url_for("receiver_portal"))
    success, msg = db.create_claim(listing_id, session["receiver_id"])
    if success:
        # Send email to hotel
        notifier.notify_claim_confirmed(
            listing["hotel_email"], listing["hotel_name"],
            session["receiver_name"], session["receiver_type"],
            listing["food_name"], session["receiver_phone"]
        )
        flash(f"🎉 {msg} Hotel has been notified.", "success")
    else:
        flash(msg, "danger")
    return redirect(url_for("receiver_portal"))

@app.route("/receiver/logout")
def receiver_logout():
    session.clear()
    return redirect(url_for("index"))

# ── DASHBOARD ─────────────────────────────────────────────────
@app.route("/dashboard")
def dashboard():
    stats = db.get_dashboard_stats()
    # Prepare chart data as lists for JSON
    food_labels = [row["food_type"] for row in stats["food_type_data"]]
    food_values = [row["total_kg"] for row in stats["food_type_data"]]
    hotel_labels = [row["name"] for row in stats["top_hotels"]]
    hotel_values = [row["donations"] for row in stats["top_hotels"]]
    return render_template("dashboard.html",
        stats=stats,
        food_labels=food_labels,
        food_values=food_values,
        hotel_labels=hotel_labels,
        hotel_values=hotel_values
    )

# ── API: available listings (JSON) ────────────────────────────
@app.route("/api/listings")
def api_listings():
    listings = db.get_available_listings()
    return jsonify([dict(l) for l in listings])

if __name__ == "__main__":
    app.run(debug=True)
