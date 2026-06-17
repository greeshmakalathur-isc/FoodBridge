import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ── CONFIG: Fill these in with your Gmail credentials ─────────
SENDER_EMAIL = "your_email@gmail.com"
SENDER_PASSWORD = "your_app_password"   # Use Gmail App Password
# ─────────────────────────────────────────────────────────────

def send_email(to_email, subject, html_body):
    """Send an HTML email."""
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = SENDER_EMAIL
        msg["To"] = to_email
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.sendmail(SENDER_EMAIL, to_email, msg.as_string())
        return True
    except Exception as e:
        print(f"Email error: {e}")
        return False

def notify_food_available(receiver_email, receiver_name, food_name, hotel_name, quantity_kg, serves_people, expires_at):
    subject = f"🍱 Food Available Now — {food_name} from {hotel_name}"
    body = f"""
    <html><body style="font-family: Arial; background:#f5f5f5; padding:20px;">
    <div style="background:white; max-width:600px; margin:auto; padding:30px; border-radius:10px; border-top: 5px solid #2ecc71;">
        <h2 style="color:#2ecc71;">🍱 FoodBridge Alert</h2>
        <p>Hi <strong>{receiver_name}</strong>,</p>
        <p>There is food available for claiming right now!</p>
        <table style="width:100%; border-collapse:collapse; margin:20px 0;">
            <tr style="background:#f9f9f9;"><td style="padding:10px; font-weight:bold;">Food Item</td><td style="padding:10px;">{food_name}</td></tr>
            <tr><td style="padding:10px; font-weight:bold;">From Hotel</td><td style="padding:10px;">{hotel_name}</td></tr>
            <tr style="background:#f9f9f9;"><td style="padding:10px; font-weight:bold;">Quantity</td><td style="padding:10px;">{quantity_kg} kg</td></tr>
            <tr><td style="padding:10px; font-weight:bold;">Serves</td><td style="padding:10px;">{serves_people} people</td></tr>
            <tr style="background:#f9f9f9;"><td style="padding:10px; font-weight:bold;">Expires At</td><td style="padding:10px;">{expires_at}</td></tr>
        </table>
        <p>Login to <strong>FoodBridge</strong> to claim this food before it expires.</p>
        <p style="color:#aaa; font-size:12px;">FoodBridge — Connecting surplus to need 🌱</p>
    </div></body></html>
    """
    return send_email(receiver_email, subject, body)

def notify_claim_confirmed(hotel_email, hotel_name, receiver_name, receiver_type, food_name, receiver_phone):
    subject = f"✅ Your Food Has Been Claimed — {food_name}"
    body = f"""
    <html><body style="font-family: Arial; background:#f5f5f5; padding:20px;">
    <div style="background:white; max-width:600px; margin:auto; padding:30px; border-radius:10px; border-top: 5px solid #3498db;">
        <h2 style="color:#3498db;">✅ Food Claim Confirmed</h2>
        <p>Hi <strong>{hotel_name}</strong>,</p>
        <p>Your food listing has been claimed. Here are the details:</p>
        <table style="width:100%; border-collapse:collapse; margin:20px 0;">
            <tr style="background:#f9f9f9;"><td style="padding:10px; font-weight:bold;">Food Item</td><td style="padding:10px;">{food_name}</td></tr>
            <tr><td style="padding:10px; font-weight:bold;">Claimed By</td><td style="padding:10px;">{receiver_name} ({receiver_type})</td></tr>
            <tr style="background:#f9f9f9;"><td style="padding:10px; font-weight:bold;">Contact</td><td style="padding:10px;">{receiver_phone}</td></tr>
        </table>
        <p>Please coordinate with them for pickup. Thank you for reducing food waste! 🙏</p>
        <p style="color:#aaa; font-size:12px;">FoodBridge — Connecting surplus to need 🌱</p>
    </div></body></html>
    """
    return send_email(hotel_email, subject, body)
