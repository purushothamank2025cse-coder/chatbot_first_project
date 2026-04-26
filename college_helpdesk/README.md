# 🎓 College Helpdesk Chatbot

A full-stack web application built with **Django + MongoDB + Vanilla JS**.
Students can ask queries and get instant responses via a keyword-matching chatbot.
Admins can manage FAQs through a dedicated panel.

---

## 📁 Project Structure

```
college_helpdesk/
│
├── manage.py
├── requirements.txt
├── .env.example
│
├── college_helpdesk/          # Django project settings
│   ├── __init__.py
│   ├── settings.py            # MongoDB + CORS + static config
│   ├── urls.py                # Main URL router
│   └── wsgi.py
│
├── chatbot/                   # Django app
│   ├── __init__.py
│   ├── models.py              # MongoEngine models (FAQ, UnansweredQuery)
│   ├── views.py               # All API endpoint handlers
│   ├── urls.py                # App-level URL patterns
│   ├── chatbot_logic.py       # Keyword matching NLP engine
│   └── admin.py
│
└── frontend/                  # HTML templates + static assets
    ├── index.html             # Chatbot UI
    ├── admin_panel.html       # Admin management UI
    └── static/
        ├── style.css          # All styles
        ├── script.js          # Chat page logic
        └── admin.js           # Admin panel logic
```

---

## ⚙️ Setup Instructions

### Step 1 — Prerequisites

Make sure these are installed:
- Python 3.10+
- MongoDB Community Server (running locally on port 27017)
- pip

### Step 2 — Clone / download the project

```bash
cd your-workspace
# place the college_helpdesk folder here
cd college_helpdesk
```

### Step 3 — Create a virtual environment

```bash
python -m venv venv

# Windows:
venv\Scripts\activate

# macOS / Linux:
source venv/bin/activate
```

### Step 4 — Install dependencies

```bash
pip install -r requirements.txt
```

### Step 5 — Configure environment

```bash
cp .env.example .env
# Edit .env if needed (MongoDB host, port, db name)
```

### Step 6 — Download NLTK stopwords (optional but recommended)

```bash
python -c "import nltk; nltk.download('stopwords')"
```

### Step 7 — Run database migrations (for Django's built-in auth)

```bash
python manage.py migrate
```

### Step 8 — Start the server

```bash
python manage.py runserver
```

### Step 9 — Seed default FAQs

Open a browser and call:
```
POST http://127.0.0.1:8000/api/seed/
```

Or use curl:
```bash
curl -X POST http://127.0.0.1:8000/api/seed/
```

Or click the **"Seed Default FAQs"** button in the Admin Panel.

---

## 🌐 Usage

| URL                              | Description              |
|----------------------------------|--------------------------|
| http://127.0.0.1:8000/           | Student chatbot UI       |
| http://127.0.0.1:8000/admin-panel/ | Admin management panel |

---

## 🔌 API Endpoints

| Method | Endpoint                           | Description                  |
|--------|------------------------------------|------------------------------|
| POST   | /api/chat/                         | Send a message to the chatbot|
| GET    | /api/faqs/                         | List all FAQs                |
| POST   | /api/faqs/add/                     | Add a new FAQ                |
| DELETE | /api/faqs/<id>/                    | Delete an FAQ                |
| GET    | /api/unanswered/                   | List unresolved queries      |
| PATCH  | /api/unanswered/<id>/resolve/      | Mark a query as resolved     |
| POST   | /api/seed/                         | Seed default FAQs            |

### Example: Chat API

**Request:**
```json
POST /api/chat/
{
  "message": "Tell me about the admission process"
}
```

**Response:**
```json
{
  "user_message": "Tell me about the admission process",
  "bot_reply": "🎓 Admission Process: ...",
  "matched": true,
  "faq_id": "64abc..."
}
```

---

## 🤖 Chatbot Logic

1. User input is **lowercased** and **tokenised** (punctuation removed, stopwords stripped).
2. Each FAQ's `keywords` list (plus its question words) is compared against the tokens.
3. The FAQ with the **highest keyword overlap** score wins (score ≥ 1).
4. If no FAQ matches:
   - The query is saved to the `unanswered_query` MongoDB collection.
   - The bot replies: *"Sorry, I don't have an answer for that right now…"*

---

## 🗄️ MongoDB Collections

### `faq`
```json
{
  "_id":        "ObjectId",
  "question":   "What is the admission process?",
  "answer":     "Fill the form...",
  "keywords":   ["admission", "apply", "enroll"],
  "category":   "admissions",
  "created_at": "2024-01-01T00:00:00"
}
```

### `unanswered_query`
```json
{
  "_id":         "ObjectId",
  "query_text":  "What is the WiFi password?",
  "timestamp":   "2024-01-01T12:30:00",
  "is_resolved": false
}
```

---

## 🛠 Tech Stack

| Layer     | Technology                   |
|-----------|------------------------------|
| Backend   | Django 4.2, DRF              |
| Database  | MongoDB (via MongoEngine)    |
| Frontend  | HTML5, CSS3, Vanilla JS      |
| Chatbot   | Keyword matching + NLTK      |

---

## 📦 requirements.txt

```
Django==4.2.7
djangorestframework==3.14.0
mongoengine==0.27.0
pymongo==4.6.0
django-cors-headers==4.3.1
nltk==3.8.1
python-dotenv==1.0.0
```
