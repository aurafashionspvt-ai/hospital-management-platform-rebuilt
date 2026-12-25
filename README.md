# Hospital Management Platform (rebuilt)

Private repository rebuilt from the earlier project plan after the previous repository was deleted. This is a **development foundation**, not a complete or production-ready hospital information system.

## Stack
Node.js + Express, Python + FastAPI, SQLite for development, Firebase Authentication for production identity. A local preview mode is available without Firebase.

## Run
1. `npm install`
2. Copy `.env.example` to `.env` and configure Firebase Admin credentials outside Git.
3. `npm start` to run the authenticated API on `127.0.0.1:3300`.
4. `node preview/server.js` to run the role dashboard preview at `127.0.0.1:3500` without Firebase.
5. Python: `pip install -r python-service/requirements.txt` then `uvicorn main:app --app-dir python-service --port 8000`.

## Status
Restored: full feature roadmap, RBAC policy, tenant onboarding backend, basic patient/encounter/clinical entry API, department workflow records, dashboard preview, Python service scaffold.

Not restored as a literal Git history: deleted commits, PRs, issues and branch metadata. Not complete: dedicated clinical modules, live role dashboards, identity-linked patient portal, subscriptions, production onboarding and deployment.

**Use synthetic data only.** No real patient information until security, privacy, regulatory and clinical acceptance testing is complete.
