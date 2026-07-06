from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from src.database import get_db
from src.bookings import schemas, service

router = APIRouter(prefix="/bookings", tags=["Bookings"])

# В реальном приложении user_id будет извлекаться из JWT токена текущего авторизованного юзера.
# Для простоты прототипа мы передаем user_id как query параметр (или заголовком X-User-ID)
def get_current_user_id(x_user_id: Optional[int] = 1):
    # По умолчанию считаем, что юзер с id=1 вошел в систему
    return x_user_id

@router.get("/my", response_model=List[schemas.BookingResponse])
def get_my_bookings(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    return service.get_user_bookings(db, user_id)

@router.post("", response_model=schemas.BookingResponse, status_code=status.HTTP_201_CREATED)
def create_booking(
    booking_data: schemas.BookingCreate,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    return service.create_booking(db, user_id, booking_data)

@router.post("/{booking_id}/cancel", response_model=schemas.BookingResponse)
def cancel_booking(
    booking_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    return service.cancel_booking(db, booking_id, user_id)

@router.post("/{booking_id}/rate", response_model=schemas.RatingResponse)
def rate_booking(
    booking_id: int,
    rating_data: schemas.RatingCreate,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    return service.rate_booking(db, booking_id, user_id, rating_data)
