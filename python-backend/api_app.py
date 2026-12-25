"""Canonical Phase 1 ASGI entrypoint: includes legacy generic APIs and doctor booking.

Run from python-backend: uvicorn api_app:app --reload
Future modules should be mounted here as routers, not implemented in Node.js.
"""
from main import app
from doctor_booking import router as doctor_booking_router

app.include_router(doctor_booking_router)
