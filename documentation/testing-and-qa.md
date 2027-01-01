# Testing and Quality Assurance

## Test layers

| Layer | Tooling | Coverage |
| --- | --- | --- |
| Research units | pytest | Model utilities, metrics, preprocessing and analysis helpers. |
| API and database | pytest + FastAPI TestClient/HTTPX | Auth/session routes, liveness/readiness, history behavior, Alembic schema, validation, and upload errors. Inference is stubbed. |
| Frontend source contract | pytest | React entry, typed same-origin API, and accessibility-state source checks. |
| Browser and accessibility | Playwright + axe-core | Rendered sign-in state and selected WCAG 2.2 A/AA automated rules. |
| Performance review | Lighthouse | Manual or CI review when a representative built app and target runtime are available. |

## Run checks

Install Python app/dev and frontend dependencies as described in the [development setup](development-environment-setup.md). Then:

```powershell
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
npm --prefix frontend run build
npm --prefix frontend exec playwright install chromium
npm --prefix frontend run test:e2e
```

Tests use temporary SQLite for isolated SQLAlchemy migration/CRUD checks and stub model availability/inference at the API boundary. They do not exercise PostgreSQL's production service, a real checkpoint, clinical suitability, or real patient data. Run the app against local PostgreSQL separately for integration checks.

## Limits

Automated axe checks cover only the tested sign-in view and do not establish WCAG conformance. Browser/screen-reader manual review, real model inference, dependency security review, load testing, and hosted-environment validation remain separate work. Do not use clinical outcomes as an acceptance test for this research prototype.
