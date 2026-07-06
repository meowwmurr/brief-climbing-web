from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Optional
from src.bookings.models import BookingStatus
from src.slots.schemas import SlotResponse

class GearRentalBase(BaseModel):
    needs_shoes: bool = False
    shoes_size: Optional[int] = None
    needs_harness: bool = False

class GearRentalCreate(GearRentalBase):
    pass

class GearRentalResponse(GearRentalBase):
    id: int
    total_price: float

    model_config = ConfigDict(from_attributes=True)

class BookingCreate(BaseModel):
    slot_id: int
    rent_gear: Optional[GearRentalCreate] = None

class BookingResponse(BaseModel):
    id: int
    user_id: int
    slot_id: int
    status: BookingStatus
    created_at: datetime
    slot: Optional[SlotResponse] = None
    rental: Optional[GearRentalResponse] = None

    model_config = ConfigDict(from_attributes=True)

class RatingCreate(BaseModel):
    score: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None

class RatingResponse(BaseModel):
    id: int
    booking_id: int
    user_id: int
    trainer_id: int
    score: int
    comment: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
