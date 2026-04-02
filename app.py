# ============================================================
#  app.py — TransitBot Flask Backend
#  Handles chat logic, SQLite bookings, and API endpoints
# ============================================================

import sqlite3
import random
import string
import os
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

# ── Database path ────────────────────────────────────────────
DB_PATH = os.path.join(os.path.dirname(__file__), "bookings.db")

# ── Sample ticket prices ─────────────────────────────────────
PRICES = {
    ("Lagos", "Abuja"):       4500,
    ("Abuja", "Lagos"):       4500,
    ("Lagos", "Port Harcourt"): 3800,
    ("Port Harcourt", "Lagos"): 3800,
    ("Abuja", "Kano"):        2500,
    ("Kano", "Abuja"):        2500,
    ("Lagos", "Ibadan"):      1200,
    ("Ibadan", "Lagos"):      1200,
    ("Enugu", "Lagos"):       4200,
    ("Lagos", "Enugu"):       4200,
}

# ── Available routes ─────────────────────────────────────────
ROUTES = [
    "Lagos → Abuja",
    "Lagos → Port Harcourt",
    "Lagos → Ibadan",
    "Lagos → Enugu",
    "Abuja → Kano",
    "Enugu → Lagos",
]

# ── Conversation session store (keyed by session_id) ─────────
# Structure: { session_id: { "state": str, "data": dict } }
sessions = {}


# ════════════════════════════════════════════════════════════
#  Database helpers
# ════════════════════════════════════════════════════════════

def init_db():
    """Create the bookings table if it doesn't already exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            departure    TEXT    NOT NULL,
            destination  TEXT    NOT NULL,
            travel_date  TEXT    NOT NULL,
            booking_code TEXT    NOT NULL UNIQUE,
            status       TEXT    NOT NULL DEFAULT 'On Time'
        )
    """)
    conn.commit()
    conn.close()


def save_booking(departure, destination, travel_date, booking_code):
    """Insert a new booking row and return its id."""
    # Randomly assign a realistic status
    status = random.choice(["On Time", "On Time", "On Time", "Delayed"])
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO bookings (departure, destination, travel_date, booking_code, status) "
        "VALUES (?, ?, ?, ?, ?)",
        (departure, destination, travel_date, booking_code, status)
    )
    conn.commit()
    conn.close()


def find_booking(booking_code):
    """Return booking row dict or None if not found."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row          # lets us access columns by name
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM bookings WHERE booking_code = ?",
        (booking_code.upper(),)
    )
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def generate_code(length=6):
    """Generate a random uppercase alphanumeric booking code."""
    chars = string.ascii_uppercase + string.digits
    return "".join(random.choices(chars, k=length))


# ════════════════════════════════════════════════════════════
#  Chat-state machine
# ════════════════════════════════════════════════════════════

def process_message(session_id, user_text):
    """
    Rule-based state machine.
    States: idle → book_dep → book_dest → book_date
            idle → track_code
    Returns a reply string (may contain HTML for formatting).
    """
    text = user_text.strip()
    text_lower = text.lower()

    # Retrieve or create session
    session = sessions.setdefault(session_id, {"state": "idle", "data": {}})
    state = session["state"]

    # ── IDLE state ───────────────────────────────────────────
    if state == "idle":

        if "book" in text_lower:
            session["state"] = "book_dep"
            session["data"] = {}
            return "🚌 Great! Let's get you booked.\n\nPlease enter your <strong>departure city</strong>:"

        elif "track" in text_lower:
            session["state"] = "track_code"
            return "🔍 Sure! Please enter your <strong>6-character booking code</strong>:"

        elif "price" in text_lower or "fare" in text_lower:
            lines = ["💰 <strong>Current Ticket Prices</strong>\n"]
            for (dep, dest), price in PRICES.items():
                lines.append(f"  {dep} → {dest}: <strong>₦{price:,}</strong>")
            return "\n".join(lines)

        elif "route" in text_lower or "available" in text_lower:
            lines = ["🗺️ <strong>Available Routes</strong>\n"]
            for r in ROUTES:
                lines.append(f"  • {r}")
            lines.append("\nType <strong>book</strong> to reserve a seat!")
            return "\n".join(lines)

        elif "help" in text_lower or "hi" in text_lower or "hello" in text_lower:
            return (
                "👋 Hello! I'm <strong>TransitBot</strong>. Here's what I can do:\n\n"
                "  • Type <strong>book</strong> — Reserve a bus ticket\n"
                "  • Type <strong>track</strong> — Track your booking\n"
                "  • Type <strong>price</strong> — View ticket fares\n"
                "  • Type <strong>routes</strong> — See available routes"
            )

        else:
            return (
                "🤔 Sorry, I didn't understand that.\n\n"
                "Please type <strong>book</strong>, <strong>track</strong>, "
                "<strong>price</strong>, or <strong>routes</strong>."
            )

    # ── BOOKING flow ─────────────────────────────────────────
    elif state == "book_dep":
        session["data"]["departure"] = text.title()
        session["state"] = "book_dest"
        return f"✅ Departure: <strong>{text.title()}</strong>\n\nNow enter your <strong>destination city</strong>:"

    elif state == "book_dest":
        session["data"]["destination"] = text.title()
        session["state"] = "book_date"
        return f"✅ Destination: <strong>{text.title()}</strong>\n\nFinally, enter your <strong>travel date</strong> (e.g. 2025-07-20):"

    elif state == "book_date":
        departure   = session["data"]["departure"]
        destination = session["data"]["destination"]
        travel_date = text

        # Generate a unique code
        code = generate_code()
        while find_booking(code):          # ensure uniqueness
            code = generate_code()

        # Look up price if route is known
        price_key = (departure, destination)
        price_info = f"₦{PRICES[price_key]:,}" if price_key in PRICES else "Contact office for pricing"

        save_booking(departure, destination, travel_date, code)

        # Reset session
        session["state"] = "idle"
        session["data"] = {}

        return (
            "🎉 <strong>Booking Confirmed!</strong>\n\n"
            f"  📍 From:  <strong>{departure}</strong>\n"
            f"  📍 To:    <strong>{destination}</strong>\n"
            f"  📅 Date:  <strong>{travel_date}</strong>\n"
            f"  💰 Fare:  <strong>{price_info}</strong>\n"
            f"  🎫 Code:  <strong>{code}</strong>\n\n"
            "Please save your booking code — you'll need it to track your bus."
        )

    # ── TRACKING flow ────────────────────────────────────────
    elif state == "track_code":
        session["state"] = "idle"
        booking = find_booking(text)

        if not booking:
            return (
                f"❌ No booking found for code <strong>{text.upper()}</strong>.\n\n"
                "Please double-check and try again, or type <strong>book</strong> to make a new reservation."
            )

        status_icon = {"On Time": "🟢", "Delayed": "🟡", "Arrived": "✅"}.get(booking["status"], "⚪")

        return (
            f"🔍 <strong>Booking Found!</strong>\n\n"
            f"  📍 From:   <strong>{booking['departure']}</strong>\n"
            f"  📍 To:     <strong>{booking['destination']}</strong>\n"
            f"  📅 Date:   <strong>{booking['travel_date']}</strong>\n"
            f"  🎫 Code:   <strong>{booking['booking_code']}</strong>\n"
            f"  {status_icon} Status: <strong>{booking['status']}</strong>"
        )

    # Fallback (should never reach here)
    session["state"] = "idle"
    return "Something went wrong. Type <strong>help</strong> to start again."


# ════════════════════════════════════════════════════════════
#  Routes
# ════════════════════════════════════════════════════════════

@app.route("/")
def index():
    """Serve the main HTML page."""
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    """
    Accepts JSON: { "message": str, "session_id": str }
    Returns JSON: { "reply": str }
    """
    body = request.get_json(silent=True) or {}
    user_message = body.get("message", "").strip()
    session_id   = body.get("session_id", "default")

    if not user_message:
        return jsonify({"reply": "Please type a message."}), 400

    reply = process_message(session_id, user_message)
    return jsonify({"reply": reply})


# ════════════════════════════════════════════════════════════
#  Entry point
# ════════════════════════════════════════════════════════════

if __name__ == "__main__":
    init_db()                          # ensure table exists on startup
    print("🚌 TransitBot server running at http://127.0.0.1:5000")
    app.run(debug=True)
