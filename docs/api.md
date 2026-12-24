# Authenticated API

Start `npm start` after configuring Firebase Admin credentials. All protected routes require `Authorization: Bearer <Firebase ID token>`. Tenant routes also require `X-Tenant-ID` and server-verified active membership.

- `POST /api/onboarding/applications` submits hospital application.
- `GET /api/onboarding/my-applications` returns applicant statuses.
- `GET /api/platform/applications` and `POST /api/platform/applications/:id/decision` require trusted platform admin UID.
- `GET /api/my-tenants` returns memberships.
- `GET /api/tenant/me` returns effective role and permissions.
- `PUT /api/tenant/members/:uid` changes staff role (hospital admin only).
- `GET,POST /api/tenant/patients` manage patient directory.
- `POST /api/tenant/encounters` creates OPD/IPD/emergency/telemedicine encounter.
- `GET,POST /api/tenant/encounters/:id/entries` access selected clinical entry types.
- `GET,POST /api/tenant/workflows/:module` manage generic department tasks.
- `PATCH /api/tenant/workflows/:module/:id` updates task status.

**Not production ready.** Hospital approval currently checks only a platform admin decision; licensing is not independently verified. Clinical entries are plain text prototypes, not validated medical orders. No patient-level care-team authorization, professional license checks, structured clinical terminology, electronic signatures or production audit controls. Do not use real patient data.
