# 🤖 WhatsApp AI Search Agent

> An intelligent WhatsApp bot that searches the internet and returns structured, clean results — powered by **Google Gemini AI** + **Scrapling** + **SerpAPI**.

---

## What It Does

Send any of these to the WhatsApp number and get instant results:

| Query Example | What Happens |
|---|---|
| "Top 10 plumbers in Chennai" | Returns name, phone, address, rating |
| "Best hospitals near Anna Nagar" | Maps search + contact numbers |
| "Find Python developers on LinkedIn" | Public LinkedIn profiles |
| "Latest AI news today" | Top news articles with links |
| "Best digital marketing companies Chennai" | Company list with websites |
| "Show more plumbers" | Remembers your previous query |

---

## Architecture

```
User WhatsApp Message
        ↓
  WhatsApp Cloud API Webhook  (Flask /webhook)
        ↓
  Layer 2: Intent Detection   (Gemini AI)
        ↓
  Layer 3: Tool Router        (Google / Maps / LinkedIn / News)
        ↓
  Layer 4: Extraction Engine  (Scrapling + validation)
        ↓
  Layer 5: AI Answer Gen      (Gemini AI)
        ↓
  WhatsApp Reply
```

---

## Hosting — Render.com (Free)

1. Push this project to a GitHub repo
2. Go to [render.com](https://render.com) → New → Web Service
3. Connect your GitHub repo
4. The included `render.yaml` auto-configures everything including a free PostgreSQL database
5. Add your environment variables (see below)
6. Render gives you a public URL like `https://whatsapp-ai-agent.onrender.com`
7. Set that URL as your Meta webhook callback

**Free tier note:** The service spins down after 15 minutes of inactivity. The first message after a sleep period takes ~30 seconds to respond while Render wakes it up. All subsequent messages are fast.

---

## WhatsApp Setup (Meta Business)

### Step 1 — Create a Meta App
1. Go to [developers.facebook.com](https://developers.facebook.com)
2. Create a new app → Business type
3. Add the **WhatsApp** product
4. Go to WhatsApp → API Setup
5. Copy your **Phone Number ID** and **Temporary Access Token**

### Step 2 — Get a Permanent Token
1. In Meta Business Suite → System Users → Add System User
2. Give it full access to your WhatsApp Business Account
3. Generate a token → Save as `WHATSAPP_ACCESS_TOKEN`

### Step 3 — Configure Webhook
1. In WhatsApp → Configuration → Webhook
2. Set Callback URL: `https://your-app-url.onrender.com/webhook`
3. Set Verify Token: same value as your `WHATSAPP_VERIFY_TOKEN` env var
4. Subscribe to: `messages`

### Step 4 — WhatsApp Link for Users
After setup, anyone can start chatting with your bot by visiting:

```
https://wa.me/YOUR_BUSINESS_NUMBER
```

Replace `YOUR_BUSINESS_NUMBER` with your WhatsApp Business number (with country code, no + symbol, e.g. `14155552671`).

**Or with a pre-filled message:**
```
https://wa.me/YOUR_BUSINESS_NUMBER?text=Hello
```

Share this link on your website, social media, or QR code — any user who clicks it opens WhatsApp and can start chatting with your bot immediately.

---

## Environment Variables

Add these in Render → your service → Environment:

| Variable | Description | Where to Get |
|---|---|---|
| `WHATSAPP_PHONE_NUMBER_ID` | Your WA phone number ID | Meta Developer Console |
| `WHATSAPP_ACCESS_TOKEN` | Permanent access token | Meta System User |
| `WHATSAPP_VERIFY_TOKEN` | Any string you choose | You create this |
| `GEMINI_API_KEY` | Gemini API key (free) | aistudio.google.com |
| `SERPAPI_KEY` | SerpAPI key for search | serpapi.com (100 free/month) |
| `SECRET_KEY` | Flask secret (any random string) | Generate randomly |
| `DATABASE_URL` | PostgreSQL URL | Render auto-fills from the DB it creates |

---

## Local Development

```bash
# Enter directory
cd whatsapp-agent

# Create virtual environment
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy and fill env
cp .env.example .env
# Edit .env with your API keys

# Run locally
python main.py

# Test webhook locally with ngrok
ngrok http 8000
# Use the ngrok HTTPS URL as your Meta webhook URL
```

---

## Free API Keys

| Service | Free Tier | Link |
|---|---|---|
| SerpAPI | 100 searches/month | [serpapi.com](https://serpapi.com) |
| Google Gemini | Free (15 RPM, 1M tokens/day) | [aistudio.google.com](https://aistudio.google.com/app/apikey) |
| Meta WhatsApp | Free (you pay nothing) | [developers.facebook.com](https://developers.facebook.com) |
| Render | Free web service + free PostgreSQL | [render.com](https://render.com) |

---

## Project Structure

```
whatsapp-agent/
├── main.py                    # Flask app + all routes + admin dashboard
├── requirements.txt
├── Procfile                   # For Render/Heroku
├── render.yaml                # Render auto-deploy config
├── .env.example               # Environment template
├── config/
│   └── settings.py            # Centralised config
└── app/
    ├── agent/
    │   ├── intent.py          # Layer 2: Intent detection (Gemini)
    │   ├── orchestrator.py    # Agentic workflow orchestrator
    │   └── responder.py       # Layer 5: AI answer generation
    ├── tools/
    │   ├── search_tools.py    # Layer 3: All search tools
    │   └── router.py          # Intent → Tool mapping
    ├── extraction/
    │   └── engine.py          # Layer 4: Clean, validate, deduplicate
    ├── whatsapp/
    │   └── client.py          # WA Cloud API sender + parser
    └── models/
        └── database.py        # SQLAlchemy DB models
```

---

## Admin Dashboard

After deployment, visit `https://your-app.onrender.com/admin` to see:

- 📊 Total users, searches, messages
- 🔍 All search queries with intent, tool used, results count, execution time
- 💬 Full conversation history
- 📋 Step-by-step agent execution logs
- 👥 User management

**Login:** First 16 characters of your `SECRET_KEY`

---

## Adding More Tools

To add a new search tool:

1. Add a function in `app/tools/search_tools.py`
2. Add a new `Intent` in `app/agent/intent.py`
3. Map it in `app/tools/router.py`'s `INTENT_TOOL_MAP`
4. Update the intent detection system prompt

---

## Rate Limits

- 30 messages per user per hour (configurable via `MAX_REQUESTS_PER_USER_PER_HOUR`)
- Admin can block users via DB
- All rate limits stored in DB with hourly reset

---

## Testing Locally Without WhatsApp

```bash
# POST a test message to simulate WhatsApp
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "entry": [{
      "changes": [{
        "value": {
          "contacts": [{"wa_id": "919876543210", "profile": {"name": "Test User"}}],
          "messages": [{"from": "919876543210", "type": "text", "text": {"body": "Top 5 plumbers in Chennai"}, "id": "test123"}]
        }
      }]
    }]
  }'
```
