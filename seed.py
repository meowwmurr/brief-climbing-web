from sqlalchemy.orm import Session
from src.database import SessionLocal, engine
from src.config import settings
from src.auth.models import User
from src.trainers.models import Trainer
from src.slots.models import Slot, SlotZone
from src.bookings.models import Booking # Импорт для регистрации связи
from datetime import datetime, timedelta

def seed_db():
    print(f"Using DATABASE_URL from settings: {settings.DATABASE_URL}")
    db = SessionLocal()
    
    # Добавляем инструкторов, если их нет
    if not db.query(Trainer).first():
        trainers = [
            Trainer(first_name="Ольга", last_name="Рогачёва"),
            Trainer(first_name="Алексей", last_name="Соколов"),
        ]
        db.add_all(trainers)
        db.commit()
    
    # Добавляем тестового пользователя, если его нет
    if not db.query(User).filter(User.id == 1).first():
        test_user = User(id=1, first_name="Тест", last_name="Пользователь", phone="+79990000000")
        db.add(test_user)
        db.commit()
    
    trainer = db.query(Trainer).first()
    
    # Добавляем 2 слота для каждой зоны
    if not db.query(Slot).first():
        slots = [
            Slot(trainer=trainer, start_time=datetime.now() + timedelta(days=1), end_time=datetime.now() + timedelta(days=1, hours=1.5), zone=SlotZone.bouldering, max_capacity=8, price=500),
            Slot(trainer=trainer, start_time=datetime.now() + timedelta(days=2), end_time=datetime.now() + timedelta(days=2, hours=1.5), zone=SlotZone.bouldering, max_capacity=8, price=500),
            Slot(trainer=trainer, start_time=datetime.now() + timedelta(days=1), end_time=datetime.now() + timedelta(days=1, hours=1.5), zone=SlotZone.rope, max_capacity=16, price=700),
            Slot(trainer=trainer, start_time=datetime.now() + timedelta(days=3), end_time=datetime.now() + timedelta(days=3, hours=1.5), zone=SlotZone.rope, max_capacity=16, price=700),
        ]
        db.add_all(slots)
        db.commit()
    
    db.close()
    print("База данных наполнена тестовыми данными.")

if __name__ == "__main__":
    seed_db()
