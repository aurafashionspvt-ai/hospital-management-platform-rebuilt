"""Doctor availability and appointment booking API. Development use with synthetic data only.

All timestamps are UTC ISO-8601 with Z suffix; slots are half-open [start,end).
Include this router in main.py with: from doctor_booking import router; app.include_router(router)
"""
import sqlite3
import uuid
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from main import connect, identity, require

router = APIRouter(prefix='/api/booking', tags=['doctor booking'])

def utc(value: str) -> datetime:
    try:
        d = datetime.fromisoformat(value.replace('Z', '+00:00'))
        if d.tzinfo is None or d.utcoffset() != timedelta(0):
            raise ValueError('UTC required')
        return d.astimezone(timezone.utc)
    except (ValueError, TypeError):
        raise HTTPException(422, 'Use UTC ISO-8601 timestamp, e.g. 2027-01-10T09:00:00Z')

def stamp(d):
    return d.isoformat(timespec='seconds').replace('+00:00', 'Z')

def init():
    with connect() as c:
        c.execute('CREATE TABLE IF NOT EXISTS booking_doctors(id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL, name TEXT NOT NULL, department TEXT NOT NULL, active INTEGER NOT NULL DEFAULT 1)')
        c.execute('CREATE TABLE IF NOT EXISTS booking_slots(id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL, doctor_id TEXT NOT NULL, starts_at TEXT NOT NULL, ends_at TEXT NOT NULL, status TEXT NOT NULL DEFAULT "available", UNIQUE(tenant_id,doctor_id,starts_at))')
        c.execute('CREATE TABLE IF NOT EXISTS booking_appointments(id TEXT PRIMARY KEY, tenant_id TEXT NOT NULL, slot_id TEXT NOT NULL, patient_id TEXT NOT NULL, status TEXT NOT NULL DEFAULT "confirmed", created_by TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)')
        c.execute('CREATE UNIQUE INDEX IF NOT EXISTS one_active_appointment_per_slot ON booking_appointments(tenant_id,slot_id) WHERE status="confirmed"')

class Doctor(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    department: str = Field(min_length=1, max_length=100)

class Slot(BaseModel):
    doctor_id: str
    starts_at: str
    ends_at: str

class Booking(BaseModel):
    slot_id: str
    patient_id: str

@router.post('/doctors', status_code=201)
def add_doctor(data: Doctor, ctx=Depends(identity)):
    if ctx['role'] not in ('hospital_admin',):
        raise HTTPException(403, 'Hospital admin required')
    init()
    key = str(uuid.uuid4())
    with connect() as c:
        c.execute('INSERT INTO booking_doctors(id,tenant_id,name,department) VALUES(?,?,?,?)', (key,ctx['tenant'],data.name.strip(),data.department.strip()))
    return {'id':key}

@router.get('/doctors')
def doctors(ctx=Depends(identity), department: str | None = None):
    require(ctx,'appointments')
    init()
    with connect() as c:
        rows=c.execute('SELECT id,name,department FROM booking_doctors WHERE tenant_id=? AND active=1 AND (? IS NULL OR department=?) ORDER BY name', (ctx['tenant'],department,department)).fetchall()
    return [dict(r) for r in rows]

@router.post('/slots', status_code=201)
def add_slot(data: Slot, ctx=Depends(identity)):
    if ctx['role'] not in ('hospital_admin',):
        raise HTTPException(403, 'Hospital admin required')
    start,end=utc(data.starts_at),utc(data.ends_at)
    if start <= datetime.now(timezone.utc) or end <= start or end-start > timedelta(hours=4):
        raise HTTPException(422,'Slot must be in the future and 1 minute to 4 hours long')
    init()
    with connect() as c:
        c.execute('BEGIN IMMEDIATE')
        doctor=c.execute('SELECT id FROM booking_doctors WHERE id=? AND tenant_id=? AND active=1',(data.doctor_id,ctx['tenant'])).fetchone()
        if not doctor: raise HTTPException(404,'Doctor not found')
        overlap=c.execute('SELECT 1 FROM booking_slots WHERE tenant_id=? AND doctor_id=? AND status!="cancelled" AND starts_at<? AND ends_at>?', (ctx['tenant'],data.doctor_id,stamp(end),stamp(start))).fetchone()
        if overlap: raise HTTPException(409,'Overlapping doctor slot')
        key=str(uuid.uuid4())
        c.execute('INSERT INTO booking_slots(id,tenant_id,doctor_id,starts_at,ends_at) VALUES(?,?,?,?,?)',(key,ctx['tenant'],data.doctor_id,stamp(start),stamp(end)))
    return {'id':key}

@router.get('/slots')
def available_slots(doctor_id: str, ctx=Depends(identity), date: str = Query(..., description='UTC YYYY-MM-DD')):
    require(ctx,'appointments')
    try: day=datetime.strptime(date,'%Y-%m-%d').replace(tzinfo=timezone.utc)
    except ValueError: raise HTTPException(422,'Date must be YYYY-MM-DD')
    init()
    with connect() as c:
        rows=c.execute('SELECT s.id,s.starts_at,s.ends_at FROM booking_slots s JOIN booking_doctors d ON d.id=s.doctor_id AND d.tenant_id=s.tenant_id WHERE s.tenant_id=? AND s.doctor_id=? AND d.active=1 AND s.status="available" AND s.starts_at>=? AND s.starts_at<? AND s.starts_at>? ORDER BY s.starts_at',(ctx['tenant'],doctor_id,stamp(day),stamp(day+timedelta(days=1)),stamp(datetime.now(timezone.utc)))).fetchall()
    return [dict(r) for r in rows]

@router.post('/appointments', status_code=201)
def book(data: Booking, ctx=Depends(identity)):
    require(ctx,'appointments',True)
    init()
    with connect() as c:
        c.execute('BEGIN IMMEDIATE')
        patient=c.execute('SELECT id FROM patients WHERE id=? AND tenant_id=?',(data.patient_id,ctx['tenant'])).fetchone()
        if not patient: raise HTTPException(404,'Patient not found in this hospital')
        slot=c.execute('SELECT s.id,s.starts_at FROM booking_slots s JOIN booking_doctors d ON d.id=s.doctor_id AND d.tenant_id=s.tenant_id WHERE s.id=? AND s.tenant_id=? AND s.status="available" AND d.active=1',(data.slot_id,ctx['tenant'])).fetchone()
        if not slot: raise HTTPException(409,'Slot unavailable')
        if utc(slot['starts_at']) <= datetime.now(timezone.utc): raise HTTPException(409,'Slot has passed')
        changed=c.execute('UPDATE booking_slots SET status="booked" WHERE id=? AND tenant_id=? AND status="available"',(data.slot_id,ctx['tenant'])).rowcount
        if not changed: raise HTTPException(409,'Slot already booked')
        key=str(uuid.uuid4())
        c.execute('INSERT INTO booking_appointments(id,tenant_id,slot_id,patient_id,created_by) VALUES(?,?,?,?,?)',(key,ctx['tenant'],data.slot_id,data.patient_id,ctx['uid']))
    return {'id':key,'status':'confirmed'}

@router.get('/appointments')
def list_bookings(ctx=Depends(identity)):
    require(ctx,'appointments')
    init()
    with connect() as c:
        rows=c.execute('SELECT a.id,a.patient_id,a.status,s.starts_at,s.ends_at,d.name AS doctor_name,d.department FROM booking_appointments a JOIN booking_slots s ON s.id=a.slot_id AND s.tenant_id=a.tenant_id JOIN booking_doctors d ON d.id=s.doctor_id AND d.tenant_id=s.tenant_id WHERE a.tenant_id=? ORDER BY s.starts_at DESC LIMIT 100',(ctx['tenant'],)).fetchall()
    return [dict(r) for r in rows]

@router.post('/appointments/{appointment_id}/cancel')
def cancel(appointment_id: str, ctx=Depends(identity)):
    require(ctx,'appointments',True)
    init()
    with connect() as c:
        c.execute('BEGIN IMMEDIATE')
        row=c.execute('SELECT slot_id FROM booking_appointments WHERE id=? AND tenant_id=? AND status="confirmed"',(appointment_id,ctx['tenant'])).fetchone()
        if not row: raise HTTPException(404,'Confirmed appointment not found')
        c.execute('UPDATE booking_appointments SET status="cancelled" WHERE id=? AND tenant_id=?',(appointment_id,ctx['tenant']))
        c.execute('UPDATE booking_slots SET status="available" WHERE id=? AND tenant_id=? AND status="booked"',(row['slot_id'],ctx['tenant']))
    return {'status':'cancelled'}
