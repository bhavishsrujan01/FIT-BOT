from sqlalchemy.orm import Session
from passlib.context import CryptContext
from models import ChatSession, SessionState, User
from services.user_service import get_user_by_username, get_user_by_id, update_user_profile
from services.meal_service import get_today_calories, log_meal
from ai.chat import ask_fitness_coach
from ai.vision import analyze_meal_image

pwd_ctx = CryptContext(schemes=["bcrypt"])

def get_or_create_session(db: Session, phone: str) -> ChatSession:
    session = db.query(ChatSession).filter_by(phone_number=phone).first()
    if not session:
        session = ChatSession(phone_number=phone, state=SessionState.IDLE)
        db.add(session)
        db.commit()
    return session

def handle_message(db: Session, phone: str, text: str, media_url: str = None) -> str:
    session = get_or_create_session(db, phone)
    text = text.strip()

    # Global logout
    if text.lower() == "logout" and session.state == SessionState.AUTHENTICATED:
        session.state = SessionState.IDLE
        session.authenticated_user_id = None
        session.temp_username = None
        db.commit()
        return "✅ Logged out successfully!\n\nSend *login* to sign back in."

    match session.state:

        case SessionState.IDLE:
            if text.lower() == "login":
                session.state = SessionState.AWAITING_USERNAME
                db.commit()
                return (
                    "💪 Welcome to *FitBot* — your personal AI fitness coach!\n\n"
                    "👤 Please enter your *username*:"
                )
            return (
                "👋 Hey! I'm *FitBot*, your WhatsApp fitness coach.\n\n"
                "Send *login* to get started."
            )

        case SessionState.AWAITING_USERNAME:
            session.temp_username = text
            session.state = SessionState.AWAITING_PASSWORD
            db.commit()
            return "🔒 Got it! Now enter your *password*:"

        case SessionState.AWAITING_PASSWORD:
            user = get_user_by_username(db, session.temp_username)
            if user and pwd_ctx.verify(text, user.hashed_password):
                session.authenticated_user_id = user.id
                session.temp_username = None
                # Check if profile is complete
                if not user.name:
                    session.state = SessionState.SETUP_NAME
                    db.commit()
                    return (
                        f"🎉 Welcome, *{user.username}*!\n\n"
                        "Let's set up your fitness profile first.\n\n"
                        "👤 What's your *full name*?"
                    )
                else:
                    session.state = SessionState.AUTHENTICATED
                    db.commit()
                    return build_welcome_back(user, db)
            else:
                session.state = SessionState.IDLE
                session.temp_username = None
                db.commit()
                return "❌ Wrong username or password.\n\nSend *login* to try again."

        case SessionState.SETUP_NAME:
            user = get_user_by_id(db, session.authenticated_user_id)
            user.name = text
            db.commit()
            session.state = SessionState.SETUP_AGE
            db.commit()
            return f"Nice to meet you, *{text}*! 🙌\n\nHow old are you? (e.g. *22*)"

        case SessionState.SETUP_AGE:
            if not text.isdigit():
                return "⚠️ Please enter a valid age as a number (e.g. *22*)"
            user = get_user_by_id(db, session.authenticated_user_id)
            user.age = int(text)
            db.commit()
            session.state = SessionState.SETUP_WEIGHT
            db.commit()
            return "⚖️ What's your current *weight in kg*? (e.g. *70*)"

        case SessionState.SETUP_WEIGHT:
            try:
                weight = float(text)
            except ValueError:
                return "⚠️ Please enter a valid weight (e.g. *70*)"
            user = get_user_by_id(db, session.authenticated_user_id)
            user.weight_kg = weight
            db.commit()
            session.state = SessionState.SETUP_HEIGHT
            db.commit()
            return "📏 What's your *height in cm*? (e.g. *175*)"

        case SessionState.SETUP_HEIGHT:
            try:
                height = float(text)
            except ValueError:
                return "⚠️ Please enter a valid height (e.g. *175*)"
            user = get_user_by_id(db, session.authenticated_user_id)
            user.height_cm = height
            db.commit()
            session.state = SessionState.SETUP_GOAL
            db.commit()
            return (
                "🎯 What's your fitness *goal*?\n\n"
                "Reply with:\n"
                "• *lose* — lose weight\n"
                "• *maintain* — stay at current weight\n"
                "• *gain* — build muscle / gain weight"
            )

        case SessionState.SETUP_GOAL:
            if text.lower() not in ["lose", "maintain", "gain"]:
                return "⚠️ Please reply with *lose*, *maintain*, or *gain*"
            user = get_user_by_id(db, session.authenticated_user_id)
            update_user_profile(
                db, user,
                name=user.name,
                age=user.age,
                weight_kg=user.weight_kg,
                height_cm=user.height_cm,
                goal=text.lower()
            )
            session.state = SessionState.AUTHENTICATED
            db.commit()
            return (
                f"✅ Profile complete!\n\n"
                f"🎯 Goal: *{text.lower()}*\n"
                f"🔥 Your daily calorie target: *{user.daily_calorie_target} kcal*\n\n"
                "You're all set! Send *help* to see what I can do 💪"
            )

        case SessionState.AUTHENTICATED:
            return handle_authenticated(db, session, text, media_url)

def handle_authenticated(db: Session, session: ChatSession,
                          text: str, media_url: str = None) -> str:
    user = get_user_by_id(db, session.authenticated_user_id)

    if text.lower() == "help":
        return (
            f"Hey *{user.name}* 👋 Here's what I can do:\n\n"
            "📸 *Send a meal photo* — detect calories\n"
            "💬 *Ask anything* — fitness & nutrition advice\n"
            "📊 *summary* — today's calorie breakdown\n"
            "👤 *profile* — your fitness profile\n"
            "🚪 *logout* — sign out"
        )

    if text.lower() == "profile":
        return (
            f"👤 *Your Profile*\n\n"
            f"Name: {user.name}\n"
            f"Age: {user.age}\n"
            f"Weight: {user.weight_kg} kg\n"
            f"Height: {user.height_cm} cm\n"
            f"Goal: {user.goal}\n"
            f"Daily target: *{user.daily_calorie_target} kcal*"
        )

    if text.lower() == "summary":
        total = get_today_calories(db, session.authenticated_user_id)
        remaining = user.daily_calorie_target - total
        status = "✅ On track!" if remaining > 0 else "⚠️ Over your limit!"
        return (
            f"📊 *Today's Summary*\n\n"
            f"Consumed: *{total} kcal*\n"
            f"Target: *{user.daily_calorie_target} kcal*\n"
            f"Remaining: *{remaining} kcal*\n\n"
            f"{status}"
        )

    # 📸 Meal photo analysis
    if media_url:
        result = analyze_meal_image(media_url)
        if result:
            meal = log_meal(
                db, user.id,
                meal_name=result["meal_name"],
                calories=result["calories"],
                protein_g=result["protein_g"],
                carbs_g=result["carbs_g"],
                fat_g=result["fat_g"],
                image_url=media_url
            )
            total = get_today_calories(db, user.id)
            remaining = user.daily_calorie_target - total
            return (
                f"📸 *Meal Detected:* {result['meal_name']}\n\n"
                f"🔥 Calories: *{result['calories']} kcal*\n"
                f"🥩 Protein: {result['protein_g']}g\n"
                f"🍞 Carbs: {result['carbs_g']}g\n"
                f"🧈 Fat: {result['fat_g']}g\n\n"
                f"✅ Logged! Today's total: *{total}/{user.daily_calorie_target} kcal*\n"
                f"Remaining: *{remaining} kcal*"
            )
        else:
            return "⚠️ Couldn't analyze that image. Please send a clearer photo of your meal."

    # 💬 AI fitness coach
    return ask_fitness_coach(db, user, text)

def build_welcome_back(user, db) -> str:
    from services.meal_service import get_today_calories
    total = get_today_calories(db, user.id)
    remaining = user.daily_calorie_target - total
    return (
        f"👋 Welcome back, *{user.name}*!\n\n"
        f"🔥 Daily target: *{user.daily_calorie_target} kcal*\n"
        f"🍽️ Consumed today: *{total} kcal*\n"
        f"✅ Remaining: *{remaining} kcal*\n\n"
        "Send *help* to see all commands 💪"
    )