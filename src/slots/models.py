from sqlalchemy import Column, Integer, String, Text, Numeric, DateTime, Enum, ForeignKey
from sqlalchemy.orm import relationship
import enum
from src.database import Base

class SlotZone(str, enum.Enum):
    bouldering = "bouldering"
    rope = "rope"

class Slot(Base):
    __tablename__ = "slots"

    id = Column(Integer, primary_key=True, index=True)
    trainer_id = Column(Integer, ForeignKey("trainers.id", ondelete="SET NULL"), nullable=True)
    start_time = Column(DateTime(timezone=True), nullable=False, index=True)
    end_time = Column(DateTime(timezone=True), nullable=False)
    zone = Column(Enum(SlotZone), nullable=False)
    max_capacity = Column(Integer, nullable=False)
    booked_count = Column(Integer, default=0)
    status = Column(String(50), default="scheduled")  # 'scheduled', 'cancelled_by_gym'
    cancel_reason = Column(Text, nullable=True)
    price = Column(Numeric(10, 2), nullable=False)

    trainer = relationship("Trainer", back_populates="slots")
    # Используем строку 'Booking', чтобы избежать циклической зависимости
    bookings = relationship("Booking", back_populates="slot")
