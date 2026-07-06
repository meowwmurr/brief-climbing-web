import pytest
from src.auth.models import User
from src.trainers.models import Trainer
from src.slots.models import Slot, SlotZone
from datetime import datetime, timedelta

@pytest.fixture
def setup_data(db_session):
    user1 = User(phone="+79990000001", first_name="Test1")
    user2 = User(phone="+79990000002", first_name="Test2")
    trainer = Trainer(first_name="Ivan", last_name="Ivanov")
    slot = Slot(
        trainer=trainer,
        start_time=datetime.now() + timedelta(days=1),
        end_time=datetime.now() + timedelta(days=1, hours=2),
        zone=SlotZone.bouldering,
        max_capacity=2,
        price=1000
    )
    db_session.add_all([user1, user2, trainer, slot])
    db_session.commit()
    return slot

def test_create_booking(client, setup_data):
    # Act
    response = client.post(
        "/api/v1/bookings?x_user_id=1",
        json={"slot_id": setup_data.id}
    )

    # Assert
    assert response.status_code == 201
    assert response.json()["slot_id"] == setup_data.id

def test_booking_capacity_limit(client, setup_data):
    # Act
    response = client.post("/api/v1/bookings?x_user_id=1", json={"slot_id": setup_data.id})
    assert response.status_code == 201
    
    # Try 2nd booking (slot capacity is 2) - should pass
    response = client.post("/api/v1/bookings?x_user_id=2", json={"slot_id": setup_data.id})
    assert response.status_code == 201

    # Try 3rd booking on 2-capacity slot - should fail
    response = client.post("/api/v1/bookings?x_user_id=1", json={"slot_id": setup_data.id})
    assert response.status_code == 409 # Conflict
