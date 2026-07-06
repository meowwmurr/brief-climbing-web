from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os

from src.database import Base, engine
# Импортируем все модели для корректной регистрации отношений
from src.auth.models import User
from src.trainers.models import Trainer
from src.slots.models import Slot
from src.bookings.models import Booking, GearRental, Rating

from src.auth.router import router as auth_router
from src.trainers.router import router as trainers_router
from src.slots.router import router as slots_router
from src.bookings.router import router as bookings_router

# Создание таблиц БД при запуске
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Скалодром Вертикаль API",
    description="API для клиентского мобильного приложения записи на тренировки",
    version="1.0.0"
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Регистрация роутеров
app.include_router(auth_router, prefix="/api/v1")
app.include_router(trainers_router, prefix="/api/v1")
app.include_router(slots_router, prefix="/api/v1")
app.include_router(bookings_router, prefix="/api/v1")

# Настройка статики и шаблонов
# Создадим папки static и templates, если их нет
os.makedirs("static", exist_ok=True)
os.makedirs("templates", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/")
def read_root(request: Request):
    # Рендеринг временного фронтенда
    return templates.TemplateResponse(request=request, name="index.html")

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "vertical_climbing_gym"}
