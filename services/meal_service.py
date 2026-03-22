from sqlalchemy.orm import Session
from models import MealLog
from datetime import datetime, date
import uuid

def log_meal(db: Session, user_id: str, meal_name: str, calories: int,
             protein_g: float, carbs_g: float, fat_g: float,
             image_url: str = None) -> MealLog:
    meal = MealLog(
        id=str(uuid.uuid4()),
        user_id=user_id,
        meal_name=meal_name,
        calories=calories,
        protein_g=protein_g,
        carbs_g=carbs_g,
        fat_g=fat_g,
        image_url=image_url
    )
    db.add(meal)
    db.commit()
    db.refresh(meal)
    return meal

def get_today_meals(db: Session, user_id: str):
    today = date.today()
    return db.query(MealLog).filter(
        MealLog.user_id == user_id,
        MealLog.logged_at >= datetime.combine(today, datetime.min.time())
    ).all()

def get_today_calories(db: Session, user_id: str) -> int:
    meals = get_today_meals(db, user_id)
    return sum(m.calories for m in meals)