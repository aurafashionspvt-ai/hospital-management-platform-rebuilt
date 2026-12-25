# Functional department dashboards (development)

This responsive UI signs in with Firebase and discovers permitted modules from the core API's verified tenant role. It supports live list and create forms for patients, appointments, beds, inventory, labs, invoices, medicines, batches and extended module records. Modules with no permitted read access are hidden. No synthetic demo fallback grants backend access.

## Run
1. From repository root: `npm install`.
2. Configure Firebase Admin credentials and `FIREBASE_PROJECT_ID` for the backend APIs; use the same `PLATFORM_DB` for all services.
3. Start `npm start`, `node src/operations.js`, `node src/pharmacy.js`, and `node src/extended-modules.js` in separate terminals.
4. Configure Firebase Web app values `FIREBASE_WEB_API_KEY`, `FIREBASE_AUTH_DOMAIN`, `FIREBASE_PROJECT_ID`, `FIREBASE_APP_ID`.
5. Start `node dashboard/server.js` and open `<scrubbed-url-domain>.
6. Sign in with a Firebase account already provisioned as an active tenant member and supply that tenant's ID.

## Limitations
- No production deployment, clinical safety validation, patient-specific care-team authorization, professional credential checks, or secure account provisioning UX.
- Forms cover basic creation and listing; not all domain-specific status changes, clinical approvals, dispensing checks, video consultations, insurance settlement or medical device integration.
- Module permissions are enforced by backend APIs. The UI is not an authorization boundary.
- All test data must be fictional. Do not expose these localhost development services to the internet.
