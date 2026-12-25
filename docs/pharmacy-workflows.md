# Pharmacy workflows: development implementation

## Implemented
- Tenant-scoped medicine catalog (name, strength, dosage form).
- Batch receiving and stock quantities with expiry dates.
- Doctor-created prescription queue with instructions and quantities.
- Pharmacist review acknowledgement.
- Dispensing transaction with batch matching, expiry check, stock check, two manual verification confirmations, stock deduction and ledger/audit record.
- Role checks through existing Firebase-authenticated hospital membership and `src/permissions.js`.

## Run
1. Run `npm install` from the repository root.
2. Configure `FIREBASE_PROJECT_ID`, Firebase Admin credentials, and `PLATFORM_DB` pointing to the same development SQLite database as the core API.
3. Start `npm start` to initialize tenant/patient tables; then run `node src/pharmacy.js` on localhost port 3700.
4. Authenticate with Firebase ID token and `X-Tenant-ID` for `/api` requests.

## API
- `GET/POST /api/medicines`
- `GET/POST /api/batches`
- `GET/POST /api/orders` (POST requires doctor)
- `POST /api/orders/:id/review` (pharmacy dispensing role)
- `POST /api/orders/:id/dispense` (pharmacy dispensing role)
- `GET /api/dispensing-ledger`

## Critical safety limitations
**Synthetic test data only. Do not use for real prescriptions or dispensing.** Manual flags do not prove a pharmacist actually verified patient identity, allergies, interactions, prescription authenticity, dose, contraindications or correct product. There is no barcode scanning, two independent patient identifiers, licensed-professional credential verification, e-signature, controlled-drug handling, recalls, returns, partial dispensing, cold-chain monitoring or clinical decision support. These must be implemented and clinically validated before production. The workflow never automatically chooses medication or dosage.

WHO medication safety: https://<scrubbed-url-domain>/quality-toolkit/qt-catalog-item/5-moments-for-medication-safety
ISMP community pharmacy best practices: https://<scrubbed-url-domain>/blogs/guidance-insights-tools/targeted-medication-safety-best-practices-for-community-pharmacy
