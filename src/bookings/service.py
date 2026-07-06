from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime, timezone
from src.bookings import models, schemas
from src.slots import models as slot_models
from src.auth import models as user_models
from src.trainers import models as trainer_models
from src.config import settings

def get_user_bookings(db: Session, user_id: int):
    return db.query(models.Booking).filter(
        models.Booking.user_id == user_id
    ).order_by(models.Booking.created_at.desc()).all()

def create_booking(db: Session, user_id: int, booking_data: schemas.BookingCreate):
    try:
        # Используем with_for_update() для пессимистической блокировки строки слота
        slot = db.query(slot_models.Slot).filter(
            slot_models.Slot.id == booking_data.slot_id
        ).with_for_update().first()

        if not slot:
            raise HTTPException(status_code=404, detail="Slot not found")

        if slot.status == "cancelled_by_gym":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot book an already cancelled slot"
            )

        # 1. Проверяем наличие мест
        if slot.booked_count >= slot.max_capacity:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="No free spots available in this group"
            )

        # 2. Проверяем, нет ли уже активного бронирования этого слота этим пользователем
        existing_booking = db.query(models.Booking).filter(
            models.Booking.user_id == user_id,
            models.Booking.slot_id == slot.id,
            models.Booking.status == models.BookingStatus.active
        ).first()
        if existing_booking:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You have already booked this slot"
            )

        # 3. Создаем бронь
        db_booking = models.Booking(
            user_id=user_id,
            slot_id=slot.id,
            status=models.BookingStatus.active
        )
        db.add(db_booking)
        db.flush() # Получаем ID для создания проката

        # 4. Обрабатываем прокат снаряжения
        if booking_data.rent_gear:
            # Рассчитаем стоимость
            total_price = 0.0
            if booking_data.rent_gear.needs_shoes:
                total_price += 150.0  # Пример тарифа
            if booking_data.rent_gear.needs_harness:
                total_price += 100.0

            rental = models.GearRental(
                booking_id=db_booking.id,
                needs_shoes=booking_data.rent_gear.needs_shoes,
                shoes_size=booking_data.rent_gear.shoes_size,
                needs_harness=booking_data.rent_gear.needs_harness,
                total_price=total_price
            )
            db.add(rental)

        # 5. Инкрементируем счетчик слота
        slot.booked_count += 1
        
        db.commit()
        db.refresh(db_booking)
        return db_booking
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

def cancel_booking(db: Session, booking_id: int, user_id: int):
    try:
        # Ищем бронирование
        booking = db.query(models.Booking).filter(
            models.Booking.id == booking_id,
            models.Booking.user_id == user_id
        ).first()

        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")

        if booking.status != models.BookingStatus.active:
            raise HTTPException(
                status_code=400,
                detail=f"Cannot cancel a booking with status: {booking.status}"
            )

        # Блокируем слот для изменения счетчика мест
        slot = db.query(slot_models.Slot).filter(
            slot_models.Slot.id == booking.slot_id
        ).with_for_update().first()

        if not slot:
             raise HTTPException(status_code=404, detail="Slot not found")

        # Проверяем политику времени отмены (CANCELLATION_WINDOW_MINUTES)
        # Сравниваем в UTC
        now_utc = datetime.now(timezone.utc)
        slot_time = slot.start_time
        if slot_time.tzinfo is None:
            slot_time = slot_time.replace(tzinfo=timezone.utc)
        slot_time_utc = slot_time.astimezone(timezone.utc)
        time_diff = slot_time_utc - now_utc

        if time_diff.total_seconds() < settings.CANCELLATION_WINDOW_MINUTES * 60:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cancellation window closed. You cannot cancel bookings less than {settings.CANCELLATION_WINDOW_MINUTES} minutes before start."
            )

        # Отменяем
        booking.status = models.BookingStatus.cancelled

        # Уменьшаем занятые места в группе

        if slot.booked_count > 0:
            slot.booked_count -= 1

        db.commit()
        db.refresh(booking)
        return booking
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

def rate_booking(db: Session, booking_id: int, user_id: int, rating_data: schemas.RatingCreate):
    try:
        booking = db.query(models.Booking).filter(
            models.Booking.id == booking_id,
            models.Booking.user_id == user_id
        ).first()

        if not booking:
            raise HTTPException(status_code=404, detail="Booking not found")

        # Можно оценивать только завершенные тренировки
        slot = db.query(slot_models.Slot).filter(slot_models.Slot.id == booking.slot_id).first()
        slot_time = slot.start_time
        if slot_time.tzinfo is None:
            slot_time = slot_time.replace(tzinfo=timezone.utc)
        if slot_time > datetime.now(timezone.utc):
            raise HTTPException(
                status_code=400,
                detail="You can only rate completed trainings"
            )

        # Проверяем, нет ли уже оценки для этой брони
        existing_rating = db.query(models.Rating).filter(models.Rating.booking_id == booking_id).first()
        if existing_rating:
            raise HTTPException(
                status_code=400,
                detail="You have already rated this training"
            )

        # Создаем оценку
        rating = models.Rating(
            booking_id=booking_id,
            user_id=user_id,
            trainer_id=slot.trainer_id,
            score=rating_data.score,
            comment=rating_data.comment
        )
        db.add(rating)
        db.flush()

        # Пересчитываем денормализованный рейтинг инструктора
        # (для простоты - сразу в этой же сессии, в реальном проекте можно выносить в Celery)
        trainer = db.query(trainer_models.Trainer).filter(trainer_models.Trainer.id == slot.trainer_id).first()
        if trainer:
            avg_score = db.query(func.avg(models.Rating.score)).filter(
                models.Rating.trainer_id == trainer.id
            ).scalar() or 0.0
            trainer.rating_cache = round(float(avg_score), 2)

        db.commit()
        db.refresh(rating)
        return rating
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
