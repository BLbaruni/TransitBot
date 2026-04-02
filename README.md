# 🚌 TransitGo — Transport Chatbot

A clean, professional transport website with an integrated AI-style rule-based chatbot.
Built with **Flask**, **SQLite**, **HTML/CSS/JS**.

---

## 📁 Project Structure

```
transport_chatbot/
├── app.py               ← Flask backend + chat logic + SQLite
├── requirements.txt     ← Python dependencies
├── bookings.db          ← Auto-created SQLite database on first run
│
├── templates/
│   └── index.html       ← Main website page
│
└── static/
    ├── style.css        ← All styling (dark theme, amber accent)
    └── script.js        ← Chat UI logic, API calls
```

---

## ⚡ Quick Start (Local Setup)

### 1. Clone / Download the project
```bash
cd transport_chatbot
```

### 2. Create & activate a virtual environment (recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
```bash
python app.py
```

### 5. Open in browser
```
http://127.0.0.1:5000
```

---

## 💬 Chatbot Commands

| What you type | What happens                                     |
|---------------|--------------------------------------------------|
| `book`        | Start a booking flow (asks departure, dest, date)|
| `track`       | Enter a booking code to get bus status           |
| `price`       | Display all ticket fares                         |
| `routes`      | Show available routes                            |
| `hello` / `help` | Show command menu                            |

---

## 🗄️ Database Schema

```sql
CREATE TABLE bookings (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    departure    TEXT    NOT NULL,
    destination  TEXT    NOT NULL,
    travel_date  TEXT    NOT NULL,
    booking_code TEXT    NOT NULL UNIQUE,
    status       TEXT    NOT NULL DEFAULT 'On Time'
);
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description              |
|--------|----------|--------------------------|
| GET    | `/`      | Serve the website        |
| POST   | `/chat`  | Process a chat message   |

**POST /chat** — Request body:
```json
{ "message": "book", "session_id": "sess_abc123" }
```

**POST /chat** — Response:
```json
{ "reply": "Great! Let's get you booked..." }
```

---

## 🛠️ Tech Stack

- **Backend**: Python 3.x, Flask
- **Database**: SQLite (zero config, file-based)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Fonts**: Syne + DM Sans (Google Fonts)
- **No external JS frameworks required**
