"""Run: uvicorn booking_app:app --reload (from python-backend directory)."""
from main import app
from doctor_booking import router

app.include_router(router)
