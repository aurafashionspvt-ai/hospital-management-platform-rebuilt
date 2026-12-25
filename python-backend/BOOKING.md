# Doctor availability booking (development)

The Python FastAPI backend provides tenant-scoped doctor directory, date-specific availability, slot booking and cancellation. All timestamps must be UTC. Only hospital admins can create doctors and slots. Receptionists and hospital admins can book/cancel, according to the existing `appointments` permission map. All routes require Firebase bearer token and `X-Tenant-Id` header. Patient must already be registered in the same tenant.

## Install into app

Add to `python-backend/main.py` **after** `app = FastAPI(...)`:

```python
from doctor_booking import router as doctor_booking_router
app.include_router(doctor_booking_router)
```

Restart the Python API. This is a development foundation; do not use real patient information.

## API

- `POST /api/booking/doctors` `{ "name": "Dr Example", "department": "Cardiology" }` (hospital admin)
- `GET /api/booking/doctors?department=Cardiology`
- `POST /api/booking/slots` `{ "doctor_id": "...", "starts_at": "2027-01-10T09:00:00Z", "ends_at": "2027-01-10T09:30:00Z" }` (hospital admin)
- `GET /api/booking/slots?doctor_id=...&date=2027-01-10`
- `POST /api/booking/appointments` `{ "patient_id": "...", "slot_id": "..." }`
- `GET /api/booking/appointments`
- `POST /api/booking/appointments/{id}/cancel`

Booking is transactional (`BEGIN IMMEDIATE`) and the unique active booking index prevents two confirmed bookings for the same slot. Availability is a hospital-admin-managed list of dated slots, not yet recurring schedules, doctor leave, holidays, or automatic reminders. There is no public unauthenticated patient booking. Add integration tests and operational safeguards before production.
