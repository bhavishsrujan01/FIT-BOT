from sqlalchemy.orm import Session
from models import User
from services.tdee import calculate_tdee
import uuid

def get_user_by_username(db: Session, username: str):
    return db.query(User).filter_by(username=username).first()

def get_user_by_id(db: Session, user_id: str):
    return db.query(User).filter_by(id=user_id).first()

def create_user(db: Session, username: str, hashed_password: str) -> User:
    user = User(
        id=str(uuid.uuid4()),
        username=username,
        hashed_password=hashed_password
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def update_user_profile(db: Session, user: User, name: str, age: int,
                         weight_kg: float, height_cm: float, goal: str) -> User:
    user.name = name
    user.age = age
    user.weight_kg = weight_kg
    user.height_cm = height_cm
    user.goal = goal
    user.daily_calorie_target = calculate_tdee(age, weight_kg, height_cm, goal)
    db.commit()
    db.refresh(user)
    return user