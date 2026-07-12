from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.exc import IntegrityError

from app.auth.security import hash_password, verify_password
from app.database import Base
from app.schemas.base import UserCreate


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def verify_password(self, plain_password: str) -> bool:
        return verify_password(plain_password, self.password_hash)

    @classmethod
    def register(cls, db, user_data: UserCreate):
        existing_user = db.query(cls).filter(
            (cls.username == user_data.username) | (cls.email == str(user_data.email))
        ).first()

        if existing_user:
            raise ValueError("Username or email already exists")

        new_user = cls(
            username=user_data.username,
            email=str(user_data.email),
            password_hash=hash_password(user_data.password),
        )

        try:
            db.add(new_user)
            db.commit()
            db.refresh(new_user)
            return new_user
        except IntegrityError:
            db.rollback()
            raise ValueError("Username or email already exists")