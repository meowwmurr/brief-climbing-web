from sqlalchemy import Column, Integer, String, Boolean, DateTime, func
from src.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(20), unique=True, nullable=False, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=True)
    is_experienced = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
