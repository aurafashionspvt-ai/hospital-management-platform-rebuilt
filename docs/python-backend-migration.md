# Architecture change: Node.js UI, Python backend

**Chosen stack:** Node.js serves the browser UI and acts as a same-origin gateway. Python FastAPI owns new backend business logic, Firebase token verification, role/tenant checks and SQLite persistence. Firebase Authentication remains the identity provider. No Firebase credentials are committed.

## Run development environment
1. Install Node packages: `npm install`.
2. Install Python packages: `pip install -r python-backend/requirements.txt`.
3. Configure `FIREBASE_PROJECT_ID`, `GOOGLE_APPLICATION_CREDENTIALS`, `FIREBASE_WEB_API_KEY`, `FIREBASE_AUTH_DOMAIN`, `FIREBASE_APP_ID` and `PLATFORM_DB` in local environment (never commit secrets).
4. Run `uvicorn main:app --app-dir python-backend --host 127.0.0.1 --port 8000`.
5. Run `node node-ui/server.js` and open http://<scrubbed-url-domain>.
6. A Firebase user must already have an active `memberships` row for the selected tenant in SQLite, provisioned by a trusted administrator.

## Implemented in this migration
- Node.js static UI, Firebase browser sign-in and same-origin gateway.
- Python API with Firebase ID-token verification and revocation checks, tenant membership and role checks.
- SQLite-backed patient directory and generic module records for appointments, beds, inventory, laboratory, billing, pharmacy, radiology, surgery, blood bank, insurance, procurement, assets, telemedicine, quality, dietary, ambulance, housekeeping, sanitation and integration tracking.
- Basic listing, creation and status update APIs for generic records; role-based module visibility.

## Not migrated or production ready
The older Node.js business APIs remain in the repository as historical development code. Their specialized workflows, including pharmacy dispensing, are **not yet ported to Python**. The Python generic records do not implement clinical decisions, dispensing, blood compatibility, claims settlement, PACS, video calling or full hospital onboarding. Do not use real patient information. Complete the migration with domain-specific schemas, professional authorization, patient-level access, audit, backup, integration and clinical/security review before deployment.
