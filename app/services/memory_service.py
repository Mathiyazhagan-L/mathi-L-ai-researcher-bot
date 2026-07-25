from sqlalchemy.orm import Session
from app.database.models import User, ChatHistory
from typing import List, Dict, Any

class MemoryService:

    @staticmethod
    def get_or_create_user(db: Session, telegram_id: str, username: str = None, first_name: str = None, last_name: str = None) -> User:
        user = db.query(User).filter(User.telegram_id == str(telegram_id)).first()
        if not user:
            user = User(
                telegram_id=str(telegram_id),
                username=username,
                first_name=first_name,
                last_name=last_name
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        return user

    @staticmethod
    def add_chat_message(db: Session, user_id: int, role: str, content: str) -> ChatHistory:
        msg = ChatHistory(user_id=user_id, role=role, content=content)
        db.add(msg)
        db.commit()
        db.refresh(msg)
        return msg

    @staticmethod
    def get_recent_history(db: Session, user_id: int, limit: int = 6) -> List[Dict[str, str]]:
        messages = db.query(ChatHistory)\
            .filter(ChatHistory.user_id == user_id)\
            .order_by(ChatHistory.created_at.desc())\
            .limit(limit).all()
        # Return in chronological order
        result = []
        for msg in reversed(messages):
            result.append({"role": msg.role, "content": msg.content})
        return result
