from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List, Optional
from src.database import get_db
from src.slots import models, schemas

router = APIRouter(prefix="/slots", tags=["Slots"])

@router.get("", response_model=List[schemas.SlotResponse])
def get_slots(
    start_date: Optional[datetime] = None,
    zone: Optional[models.SlotZone] = None,
    db: Session = Depends(get_db)
):
    # По умолчанию показываем расписание на ближайшие 7 дней (R-027)
    if not start_date:
        start_date = datetime.now()
    
    end_date = start_date + timedelta(days=7)
    
    query = db.query(models.Slot).filter(
        models.Slot.start_time >= start_date,
        models.Slot.start_time <= end_date
    )
    
    if zone:
        query = query.filter(models.Slot.zone == zone)
        
    return query.order_by(models.Slot.start_time).all()

@router.post("", response_model=schemas.SlotResponse, status_code=status.HTTP_201_CREATED)
def create_slot(slot_data: schemas.SlotCreate, db: Session = Depends(get_db)):
    new_slot = models.Slot(**slot_data.model_dump())
    db.add(new_slot)
    db.commit()
    db.refresh(new_slot)
    return new_slot
