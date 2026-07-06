from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Enum, Numeric, func
from sqlalchemy.orm import relationship
import enum
from src.database import Base

class BookingStatus(str, enum.Enum):
    active = "active"
    cancelled = "cancelled"
    cancelled_by_gym = "cancelled_by_gym"

class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    slot_id = Column(Integer, ForeignKey("slots.id", ondelete="RESTRICT"), nullable=False)
    status = Column(Enum(BookingStatus), default=BookingStatus.active, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    slot = relationship("Slot", back_populates="bookings")
    rental = relationship("GearRental", uselist=False, back_populates="booking")
    rating = relationship("Rating", uselist=False, back_populates="booking")

class GearRental(Base):
    __tablename__ = "gear_rentals"

    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id", ondelete="CASCADE"), unique=True, nullable=False)
    needs_shoes = Column(Boolean, default=False)
    shoes_size = Column(Integer, nullable=True)
    needs_harness = Column(Boolean, default=False)
    total_price = Column(Numeric(10, 2), nullable=False, default=0.00)

    booking = relationship("Booking", back_populates="rental")

class Rating(Base):
    __tablename__ = "ratings"

    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id", ondelete="CASCADE"), unique=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    trainer_id = Column(Integer, ForeignKey("trainers.id"), nullable=False)
    score = Column(Integer, nullable=False) # 1 to 5
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    booking = relationship("Booking", back_populates="rating")
