"""Python-owned hospital API development foundation. Synthetic data only."""
import json
import os
import sqlite3
import uuid
from contextlib import contextmanager
from pathlib import Path

import firebase_admin
from firebase_admin import auth, credentials
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

app = FastAPI(title='Hospital Platform Python API', version='0.2.0')
security = HTTPBearer()
DB_PATH = os.environ.get('PLATFORM_DB', 'platform.db')
# These generic module records do not replace clinical workflow validation.
MODULES = {
    'appointments': ('appointments', ['patient_id', 'doctor_uid', 'starts_at']),
    'ipd': ('ipd', ['ward', 'bed_label']),
    'inventory': ('inventory', ['item', 'quantity', 'unit']),
    'laboratory': ('laboratory', ['patient_id', 'test_name']),
    'billing': ('billing', ['patient_id', 'amount_minor']),
    'pharmacy': ('pharmacy', ['medicine_name', 'batch', 'quantity']),
    'radiology': ('radiology', ['patient_id', 'study', 'modality']),
    'surgery': ('surgery', ['patient_id', 'procedure', 'scheduled_at']),
    'blood_bank': ('blood_bank', ['component', 'blood_group', 'batch_reference']),
    'insurance': ('insurance', ['patient_id', 'payer', 'claim_reference']),
    'procurement': ('procurement', ['supplier', 'item', 'quantity']),
    'assets': ('assets', ['asset_name', 'serial_number', 'location']),
    'telemedicine': ('telemedicine', ['patient_id', 'doctor_uid', 'scheduled_at']),
    'quality': ('quality', ['incident_type', 'summary', 'severity']),
    'dietary': ('dietary', ['ward', 'meal_type', 'instructions']),
    'ambulance': ('ambulance', ['pickup', 'destination', 'dispatch_reference']),
    'housekeeping': ('housekeeping', ['area', 'task', 'assigned_team']),
    'sanitation': ('sanitation', ['area', 'task', 'assigned_team']),
    'integrations': ('integrations', ['provider', 'integration_type', 'reference']),
}
READ = {'hospital_admin': set(MODULES) | {'patients'}, 'doctor': {'patients','appointments','ipd','laboratory','radiology','pharmacy','telemedicine'}, 'nurse': {'patients','ipd','appointments'}, 'receptionist': {'patients','appointments'}, 'lab_admin': {'laboratory','inventory'}, 'lab_technician': {'laboratory'}, 'pharmacy_admin': {'pharmacy','inventory','procurement'}, 'pharmacist': {'pharmacy'}, 'billing_admin': {'billing','insurance'}, 'accountant': {'billing','insurance'}, 'radiologist': {'radiology'}, 'radiology_admin': {'radiology'}, 'surgeon': {'surgery','ipd','patients'}, 'ot_admin': {'surgery'}, 'blood_bank_admin': {'blood_bank'}, 'blood_bank_technician': {'blood_bank'}, 'inventory_manager': {'inventory','assets'}, 'procurement_officer': {'procurement'}, 'housekeeping_supervisor': {'housekeeping','sanitation'}, 'sanitation_staff': {'sanitation','housekeeping'}, 'dietitian': {'dietary'}, 'ambulance_dispatcher': {'ambulance'}, 'quality_officer': {'quality'}}
WRITE = {'hospital_admin': set(MODULES) | {'patients'}, 'doctor': {'appointments','ipd','telemedicine'}, 'nurse': {'ipd'}, 'receptionist': {'patients','appointments'}, 'lab_admin': {'laboratory'}, 'pharmacy_admin': {'pharmacy','inventory','procurement'}, 'billing_admin': {'billing'}, 'accountant': {'billing'}, 'radiology_admin': {'radiology'}, 'ot_admin': {'surgery'}, 'surgeon': {'surgery'}, 'blood_bank_admin': {'blood_bank'}, 'inventory_manager': {'inventory','assets'}, 'procurement_officer': {'procurement'}, 'housekeeping_supervisor': {'housekeeping','sanitation'}, 'sanitation_staff': {'sanitation','housekeeping'}, 'dietitian': {'dietary'}, 'ambulance_dispatcher': {'ambulance'}, 'quality_officer': {'quality'}}

@contextmanager
def connect():
    con = sqlite3.connect(DB_PATH, timeout=10)
    con.row_factory = sqlite3.Row
    con.execute('PRAGMA foreign_keys=ON')
    try:
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()

@app.on_event('startup')
def startup():
    if not os.getenv('FIREBASE_PROJECT_ID'):
        raise RuntimeError('FIREBASE_PROJECT_ID must be configured')
    if not firebase_admin._apps:
        firebase_admin.initialize_app(credentials.ApplicationDefault(), {'projectId': os.environ['FIREBASE_PROJECT_ID']})
    with connect() as con:
        con.execute('CREATE TABLE IF NOT EXISTS memberships(tenant_id TEXT NOT NULL,uid TEXT NOT NULL,role TEXT NOT NULL,active INTEGER NOT NULL DEFAULT 1,PRIMARY KEY(tenant_id,uid))')
        con.execute('CREATE TABLE IF NOT EXISTS patients(id TEXT PRIMARY KEY,tenant_id TEXT NOT NULL,name TEXT NOT NULL,dob TEXT NOT NULL DEFAULT "")')
        con.execute('CREATE TABLE IF NOT EXISTS python_module_records(id TEXT PRIMARY KEY,tenant_id TEXT NOT NULL,module TEXT NOT NULL,data_json TEXT NOT NULL,status TEXT NOT NULL DEFAULT "open",created_by TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)')
        con.execute('CREATE INDEX IF NOT EXISTS idx_python_module_scope ON python_module_records(tenant_id,module)')
        con.execute('CREATE TABLE IF NOT EXISTS python_audit(id TEXT PRIMARY KEY,tenant_id TEXT NOT NULL,actor_uid TEXT NOT NULL,action TEXT NOT NULL,record_id TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)')

class RecordInput(BaseModel):
    data: dict[str, str] = Field(default_factory=dict)

class PatientInput(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    dob: str = Field(default='', max_length=10)

class StatusInput(BaseModel):
    status: str


def identity(token: HTTPAuthorizationCredentials = Depends(security), x_tenant_id: str = Header(...)):
    try:
        decoded = auth.verify_id_token(token.credentials, check_revoked=True)
    except Exception:
        raise HTTPException(401, 'Invalid Firebase token')
    with connect() as con:
        member = con.execute('SELECT role FROM memberships WHERE tenant_id=? AND uid=? AND active=1', (x_tenant_id, decoded['uid'])).fetchone()
    if not member:
        raise HTTPException(403, 'Active tenant membership required')
    return {'uid': decoded['uid'], 'tenant': x_tenant_id, 'role': member['role']}


def require(ctx, module, write=False):
    allowed = WRITE if write else READ
    if module not in allowed.get(ctx['role'], set()):
        raise HTTPException(403, 'Permission denied')

@app.get('/health')
def health():
    return {'status':'ok'}

@app.get('/api/tenant/me')
def me(ctx=Depends(identity)):
    return {'role':ctx['role'], 'tenant_id':ctx['tenant'], 'permissions': {m: ['read'] + (['create','update'] if m in WRITE.get(ctx['role'],set()) else []) for m in sorted(READ.get(ctx['role'],set()))}}

@app.get('/api/modules')
def modules(ctx=Depends(identity)):
    return [{'module':m,'fields':fields,'actions':['read']+(['create','update'] if m in WRITE.get(ctx['role'],set()) else [])} for m,(_,fields) in MODULES.items() if m in READ.get(ctx['role'],set())]

@app.get('/api/tenant/patients')
def patients(ctx=Depends(identity)):
    require(ctx,'patients')
    with connect() as con:
        return [dict(r) for r in con.execute('SELECT id,name,dob FROM patients WHERE tenant_id=? LIMIT 100',(ctx['tenant'],))]

@app.post('/api/tenant/patients',status_code=201)
def add_patient(payload: PatientInput,ctx=Depends(identity)):
    require(ctx,'patients',True)
    key=str(uuid.uuid4())
    with connect() as con:
        con.execute('INSERT INTO patients(id,tenant_id,name,dob) VALUES(?,?,?,?)',(key,ctx['tenant'],payload.name.strip(),payload.dob))
        audit(con,ctx,'patient.created',key)
    return {'id':key}


def audit(con,ctx,action,key):
    con.execute('INSERT INTO python_audit(id,tenant_id,actor_uid,action,record_id) VALUES(?,?,?,?,?)',(str(uuid.uuid4()),ctx['tenant'],ctx['uid'],action,key))

@app.get('/api/modules/{module}/records')
def list_records(module:str,ctx=Depends(identity)):
    if module not in MODULES: raise HTTPException(404,'Unknown module')
    require(ctx,module)
    with connect() as con:
        rows=con.execute('SELECT id,module,data_json,status,created_at FROM python_module_records WHERE tenant_id=? AND module=? ORDER BY created_at DESC LIMIT 100',(ctx['tenant'],module)).fetchall()
    return [{'id':r['id'],'module':r['module'],'data':json.loads(r['data_json']),'status':r['status'],'created_at':r['created_at']} for r in rows]

@app.post('/api/modules/{module}/records',status_code=201)
def create_record(module:str,payload:RecordInput,ctx=Depends(identity)):
    if module not in MODULES: raise HTTPException(404,'Unknown module')
    require(ctx,module,True)
    fields=MODULES[module][1]
    if set(payload.data)!=set(fields) or any(not isinstance(payload.data[k],str) or not payload.data[k].strip() or len(payload.data[k])>250 for k in fields):
        raise HTTPException(422,'All module fields are required as short strings')
    key=str(uuid.uuid4())
    with connect() as con:
        con.execute('INSERT INTO python_module_records(id,tenant_id,module,data_json,created_by) VALUES(?,?,?,?,?)',(key,ctx['tenant'],module,json.dumps(payload.data),ctx['uid']))
        audit(con,ctx,'record.created',key)
    return {'id':key,'status':'open'}

@app.patch('/api/modules/{module}/records/{record_id}')
def change_status(module:str,record_id:str,payload:StatusInput,ctx=Depends(identity)):
    if module not in MODULES: raise HTTPException(404,'Unknown module')
    require(ctx,module,True)
    if payload.status not in ('open','in_progress','completed','cancelled'):
        raise HTTPException(422,'Invalid status')
    with connect() as con:
        changed=con.execute('UPDATE python_module_records SET status=? WHERE id=? AND tenant_id=? AND module=?',(payload.status,record_id,ctx['tenant'],module)).rowcount
        if not changed: raise HTTPException(404,'Record not found')
        audit(con,ctx,'record.updated',record_id)
    return {'ok':True}
