# Phase 1: Architecture stabilization

## Decisions
- Node.js is a UI/static asset server and HTTP proxy only; it must not implement clinical or operational business rules.
- Python FastAPI owns validation, Firebase token verification, tenant/role authorization, workflows, transactions, audit events and persistence.
- SQLite is retained for development; PostgreSQL migration is deferred to a later phase.
- Existing 22 roadmap categories remain in scope. No existing legacy API is removed in this phase.
- `python-backend/api_app.py` is the canonical ASGI entrypoint and includes the doctor-booking router. `main.py` remains for compatibility; `booking_app.py` remains an alias entrypoint.

## Current inventory / migration gaps
| Component | Current state | Next action |
|---|---|---|
| `node-ui/server.js` | Static UI and API proxy; configurable Python URL | Add tested CSP, request size limits and deployment tests |
| `python-backend/main.py` | Generic record APIs for 19 modules, patients, Firebase and tenant permissions | Extract core security, database, schemas, domain services and routers without changing API contracts |
| `python-backend/doctor_booking.py` | Date-specific doctor slots and booking API | Add tests, doctor leave, recurrence, timezone handling and dashboard integration |
| `src/` | Legacy Node business APIs retained in repository | Inventory endpoint-by-endpoint, migrate each workflow to Python, then deprecate only after parity tests |
| `dashboard/` and `node-ui/public/` | Dashboard implementations | Consolidate to one Node UI once feature parity is verified |
| SQLite | Development database | Define migrations, constraints and backup strategy |

## Contract and ownership
- Public UI calls `/api/...` on the Node server.
- Node forwards authorization, tenant and content-type headers to Python; Python verifies every protected request.
- Python must scope all database access to the authenticated tenant and enforce role and patient-level policies where appropriate.
- No real patient data until security and clinical validation.

## Run
1. Configure Firebase credentials and install dependencies from `python-backend/requirements.txt`.
2. From `python-backend`, run `uvicorn api_app:app --reload --host 127.0.0.1 --port 8000`.
3. Set `PYTHON_API_URL=<scrubbed-url-domain>, then run the Node UI server.
4. Use synthetic patient data only.

## Phase 1 exit criteria (not yet met)
- [ ] Full legacy Node endpoint inventory and Python parity mapping
- [ ] Dedicated Python packages for config, auth, persistence, domain services and routers
- [ ] Automated contract tests for all migrated APIs
- [ ] All frontend requests routed through Python-owned business logic
- [ ] No regression in tenant isolation, roles, patient data or booking
- [ ] CI checks, security baseline and reviewed documentation

This commit is an incremental foundation, **not** completion of Phase 1 or a production release.
