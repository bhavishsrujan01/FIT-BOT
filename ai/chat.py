from sqlalchemy.orm import Session
from models import ChatHistory, User
from ai.groq_client import chat_completion
from ai.prompts import get_fitness_coach_prompt
import uuid


def ask_fitness_coach(db: Session, user: User, question: str) -> str:
    """Chat with the AI fitness coach, maintaining conversation history."""

    # Load recent chat history (last 10 messages for context)
    history = (
        db.query(ChatHistory)
        .filter_by(user_id=user.id)
        .order_by(ChatHistory.created_at.desc())
        .limit(10)
        .all()
    )
    history.reverse()  # oldest first

    # Build messages
    messages = [{"role": "system", "content": get_fitness_coach_prompt(user)}]
    for h in history:
        messages.append({"role": h.role, "content": h.content})
    messages.append({"role": "user", "content": question})

    # Call Groq
    try:
        reply = chat_completion(messages)
    except Exception as e:
        return f"⚠️ AI error: {str(e)}\n\nPlease try again in a moment."

    # Save both user question and AI reply to history
    db.add(ChatHistory(id=str(uuid.uuid4()), user_id=user.id, role="user", content=question))
    db.add(ChatHistory(id=str(uuid.uuid4()), user_id=user.id, role="assistant", content=reply))
    db.commit()

    return reply
