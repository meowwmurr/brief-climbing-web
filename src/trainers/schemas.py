from pydantic import BaseModel, ConfigDict
from typing import Optional

class TrainerBase(BaseModel):
    first_name: str
    last_name: str
    photo_url: Optional[str] = None
    bio: Optional[str] = None
    is_active: bool = True

class TrainerCreate(TrainerBase):
    pass

class TrainerResponse(TrainerBase):
    id: int
    rating_cache: float

    model_config = ConfigDict(from_attributes=True)
