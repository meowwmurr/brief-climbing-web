from sqlalchemy import Column, Integer, String, Text, Numeric, Boolean
from sqlalchemy.orm import relationship
from src.database import Base

class Trainer(Base):
    __tablename__ = "trainers"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    photo_url = Column(String(255), nullable=True)
    bio = Column(Text, nullable=True)
    rating_cache = Column(Numeric(3, 2), default=0.00)
    is_active = Column(Boolean, default=True)

    slots = relationship("Slot", back_populates="trainer")
