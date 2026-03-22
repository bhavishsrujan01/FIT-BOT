# 🏋️ FitBot — AI-Powered WhatsApp Fitness Coach

FitBot is a WhatsApp chatbot that acts as your personal AI fitness and nutrition coach. It uses **Groq AI** for intelligent conversations and meal photo analysis.

## Features

- 🔐 **User Authentication** — Login/signup via WhatsApp
- 👤 **Profile Setup** — Age, weight, height, fitness goal
- 🔥 **TDEE Calculator** — Personalized daily calorie targets
- 📸 **Meal Photo Analysis** — Send a photo, get calories & macros (AI Vision)
- 💬 **AI Fitness Coach** — Ask any fitness/nutrition question
- 📊 **Daily Summary** — Track calories consumed vs target
- 🗂️ **Chat History** — Context-aware conversations

## Tech Stack

- **Backend:** FastAPI + Uvicorn
- **Database:** PostgreSQL + SQLAlchemy
- **AI:** Groq (LLaMA 3.3 70B for chat, LLaMA 3.2 90B Vision for images)
- **Messaging:** Twilio WhatsApp Sandbox
- **Tunnel:** ngrok (for local development)

## Setup

### 1. Clone & install
```bash
git clone https://github.com/YOUR_USERNAME/FITBOT.git
cd FITBOT
python -m venv venv
.\venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

### 2. Configure `.env`
```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/fitbot
GROQ_API_KEY=your_groq_api_key
TWILIO_ACCOUNT_SID=your_twilio_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
```

### 3. Create database
```sql
CREATE DATABASE fitbot;
```

### 4. Run
```bash
uvicorn main:app --reload --port 8000
```

### 5. Expose with ngrok
```bash
ngrok http 8000
```

Set the ngrok URL as the Twilio WhatsApp Sandbox webhook:
```
https://your-ngrok-url/webhook/whatsapp
```

## Commands (via WhatsApp)

| Command | Action |
|---------|--------|
| `login` | Start authentication |
| `help` | Show all commands |
| `profile` | View your fitness profile |
| `summary` | Today's calorie breakdown |
| `logout` | Sign out |
| *Send a photo* | Analyze meal calories |
| *Ask anything* | AI fitness advice |

## Project Structure

```
FITBOT/
├── main.py              # FastAPI app & endpoints
├── database.py          # SQLAlchemy engine & session
├── models.py            # DB models (User, MealLog, etc.)
├── session_manager.py   # WhatsApp conversation state machine
├── requirements.txt     # Python dependencies
├── .env                 # Secrets (not in git)
├── ai/
│   ├── groq_client.py   # Groq API wrapper
│   ├── chat.py          # AI fitness coach
│   ├── vision.py        # Meal photo analysis
│   └── prompts.py       # System prompts
└── services/
    ├── meal_service.py  # Meal logging & queries
    ├── user_service.py  # User CRUD
    └── tdee.py          # Calorie calculator
```

## License

MIT
