from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional
from src.slots.models import SlotZone
from src.trainers.schemas import TrainerResponse

class SlotBase(BaseModel):
    start_time: datetime
    end_time: datetime
    zone: SlotZone
    max_capacity: int
    price: float

class SlotCreate(SlotBase):
    trainer_id: Optional[int] = None

class SlotResponse(SlotBase):
    id: int
    trainer_id: Optional[int]
    booked_count: int
    status: str
    cancel_reason: Optional[str] = None
    trainer: Optional[TrainerResponse] = None

    model_config = ConfigDict(from_attributes=True)
