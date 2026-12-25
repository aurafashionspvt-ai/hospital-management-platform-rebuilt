# Operational modules (development)

Run `npm install`, configure Firebase Admin and `PLATFORM_DB` to the same local database as the onboarding API, then run `node src/operations.js`. Listens on 127.0.0.1:3600.

All `/api` routes require `Authorization: Bearer <Firebase ID token>` and `X-Tenant-ID` with active membership. Role permissions are checked in `src/permissions.js`.

Implemented CRUD foundations:
- Appointments: list, book, change status.
- Beds: list, create, assign/unassign patient.
- Inventory: list, add, adjust quantities with nonnegative check.
- Laboratory: order, list, update status/result text.
- Billing: invoice create/list/status.
- Support service tasks: create/list for housekeeping, sanitation, dietary, ambulance.

**Known limitations:** This is not a complete hospital application. There is no production payment processing, medication dispensing safety, lab result signing, verified professional identity, surgical workflows, full radiology/PACS, blood bank compatibility, insurance claim adjudication, subscription billing, patient portal, clinical coding or external integration. The operations API shares a development SQLite database with the main API. All test records must be fictional.

Before deployment, implement field-level and patient-level authorization, transactional state machines, clinical validations, immutable audit, secure backups, encryption, monitoring, tests and compliance review. Avoid marking a clinical result verified based solely on a role check.
