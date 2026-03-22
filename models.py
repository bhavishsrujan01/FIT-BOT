from sqlalchemy import Column, String, Float, Integer, DateTime, Enum as SAEnum, ForeignKey
from database import Base
import enum
import uuid
import datetime

class Goal(str, enum.Enum):
    lose = "lose"
    maintain = "maintain"
    gain = "gain"

class SessionState(str, enum.Enum):
    IDLE = "IDLE"
    AWAITING_USERNAME = "AWAITING_USERNAME"
    AWAITING_PASSWORD = "AWAITING_PASSWORD"
    SETUP_NAME = "SETUP_NAME"
    SETUP_AGE = "SETUP_AGE"
    SETUP_WEIGHT = "SETUP_WEIGHT"
    SETUP_HEIGHT = "SETUP_HEIGHT"
    SETUP_GOAL = "SETUP_GOAL"
    AUTHENTICATED = "AUTHENTICATED"

class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    name = Column(String, nullable=True)
    age = Column(Integer, nullable=True)
    weight_kg = Column(Float, nullable=True)
    height_cm = Column(Float, nullable=True)
    goal = Column(SAEnum(Goal), nullable=True)
    daily_calorie_target = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class ChatSession(Base):
    __tablename__ = "chat_sessions"
    phone_number = Column(String, primary_key=True)
    state = Column(SAEnum(SessionState), default=SessionState.IDLE)
    temp_username = Column(String, nullable=True)
    setup_step = Column(String, nullable=True)
    authenticated_user_id = Column(String, ForeignKey("users.id"), nullable=True)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow)

class MealLog(Base):
    __tablename__ = "meal_logs"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    meal_name = Column(String, nullable=False)
    calories = Column(Integer, nullable=False)
    protein_g = Column(Float, nullable=True)
    carbs_g = Column(Float, nullable=True)
    fat_g = Column(Float, nullable=True)
    image_url = Column(String, nullable=True)
    logged_at = Column(DateTime, default=datetime.datetime.utcnow)

class ChatHistory(Base):
    __tablename__ = "chat_history"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    role = Column(String, nullable=False)
    content = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)