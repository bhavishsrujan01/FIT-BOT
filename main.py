from fastapi import FastAPI, Form, Depends, Response
from sqlalchemy.orm import Session
from database import get_db, engine
from models import Base, User
from session_manager import handle_message
from passlib.context import CryptContext
from twilio.twiml.messaging_response import MessagingResponse
from dotenv import load_dotenv

load_dotenv()

# Create all tables on startup
Base.metadata.create_all(bind=engine)

app = FastAPI()
pwd_ctx = CryptContext(schemes=["bcrypt"])


@app.get("/")
def root():
    return {"status": "FitBot is running 💪"}


@app.post("/webhook/whatsapp")
async def whatsapp_webhook(
    From: str = Form(...),
    Body: str = Form(...),
    MediaUrl0: str = Form(None),  # meal photo if sent
    db: Session = Depends(get_db)
):
    phone = From.replace("whatsapp:", "")
    reply = handle_message(db, phone, Body, media_url=MediaUrl0)

    response = MessagingResponse()
    response.message(reply)
    return Response(content=str(response), media_type="application/xml")


# ── Seed a test user (run once) ──────────────────────────────
@app.post("/seed-user")
def seed_user(db: Session = Depends(get_db)):
    existing = db.query(User).filter_by(username="bhavish").first()
    if existing:
        return {"msg": "User already exists"}
    user = User(
        username="bhavish",
        hashed_password=pwd_ctx.hash("test123")
    )
    db.add(user)
    db.commit()
    return {"msg": "✅ Test user created", "username": "bhavish", "password": "test123"}