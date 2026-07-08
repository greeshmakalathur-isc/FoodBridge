# 🍱 FoodBridge

> Connecting hotel surplus food with NGOs, old age homes, and shelters.

![Python](https://img.shields.io/badge/Python-3.10+-blue) ![Flask](https://img.shields.io/badge/Flask-2.x-green) ![SQLite](https://img.shields.io/badge/Database-SQLite-orange) ![License](https://img.shields.io/badge/License-MIT-yellow)


## 🌐 Live Demo

https://foodbridge-9wdk.onrender.com/

## 🌟 What It Does

FoodBridge is a web application that:
- Lets **hotels** log their leftover food (quantity, type, expiry)
- Matches food with the **nearest NGOs, old age homes, shelters**
- Sends **email notifications** to receivers when food is available
- Tracks all donations in a **live dashboard** with charts

## 🚀 How to Run

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/foodbridge.git
cd foodbridge

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
python app.py

# 4. Open in browser
# http://localhost:5000
```

## 📁 Project Structure

```
foodbridge/
├── app.py           # Flask routes
├── database.py      # SQLite queries
├── matcher.py       # Distance-based matching
├── notifier.py      # Email alerts
├── templates/       # HTML pages
├── static/          # CSS styles
└── foodbridge.db    # Auto-created database
```

## 🛠️ Tech Stack

| Layer | Tool |
|---|---|
| Web Framework | Flask |
| Database | SQLite3 |
| Distance Matching | Geopy |
| Email Alerts | smtplib |
| Charts | Chart.js |
| Styling | Bootstrap 5 + Custom CSS |

## 📧 Email Setup

Open `notifier.py` and fill in:
```python
SENDER_EMAIL = "your_email@gmail.com"
SENDER_PASSWORD = "your_app_password"
```
Use a **Gmail App Password** (not your real password).

## 🙏 Social Impact

Every 1 kg of food saved = ~3 meals for someone in need.

Built with ❤️ to reduce food waste and feed the hungry.
