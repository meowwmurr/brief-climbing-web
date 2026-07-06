from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from src.database import get_db
from src.trainers import models, schemas

router = APIRouter(prefix="/trainers", tags=["Trainers"])

@router.get("", response_model=List[schemas.TrainerResponse])
def get_trainers(db: Session = Depends(get_db)):
    return db.query(models.Trainer).filter(models.Trainer.is_active == True).all()

@router.post("", response_model=schemas.TrainerResponse, status_code=status.HTTP_201_CREATED)
def create_trainer(trainer_data: schemas.TrainerCreate, db: Session = Depends(get_db)):
    new_trainer = models.Trainer(**trainer_data.model_dump())
    db.add(new_trainer)
    db.commit()
    db.refresh(new_trainer)
    return new_trainer
