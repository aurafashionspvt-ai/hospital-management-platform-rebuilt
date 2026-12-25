# Extended hospital suite (development)

New tenant-scoped record and status APIs for radiology, surgery, blood bank, insurance, procurement, assets, telemedicine, quality, dietary, ambulance, housekeeping, sanitation and integration tracking.

Run from repository root after installing dependencies and configuring Firebase Admin credentials: `node src/extended-modules.js`. The service binds to 127.0.0.1:3800. Use the same `PLATFORM_DB` as the onboarding API. Every `/api` request requires a verified Firebase ID token and an authorized `X-Tenant-ID`.

Endpoints: `GET /api/modules`, `GET /api/modules/:module/records`, `POST /api/modules/:module/records`, `PATCH /api/modules/:module/records/:id`. Field requirements and status options are returned by `/api/modules`.

**Limitations:** These are generic workflow records and status tracking, not full domain implementations. No DICOM/PACS, blood compatibility checking, surgical safety checklists, insurance payer integration, video calling, device interoperability, payment processing, or clinical validation is implemented. No real patient data. In particular, a status change to `issued`, `completed`, `settled`, or `reported` is only a record status, not clinical or financial authorization. Before any deployment, add domain-specific rules, identity and resource-level access, immutable audit, encryption, tests, and specialist review.
