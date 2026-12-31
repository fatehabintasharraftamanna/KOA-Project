# Testing and Quality Assurance

**Scope:** Research core, private SQLite layer, Flask API, static browser interface, and the API-to-database workflow. This report records checks that ran locally and the limits of this environment.

## Test matrix

| Test level | Coverage | Automated evidence |
| --- | --- | --- |
| Unit | Research metrics, ordinal/task mapping, image scanning/preprocessing, class weighting, database input and record validation. | `tests/test_core.py`, `backend/test_database.py` |
| Integration | Database migrations and idempotence; ownership and cascading deletion; Flask routes backed by temporary SQLite; inference adapter replaced with a deterministic stub. | `backend/test_database.py`, `backend/test_server.py` |
| System | Local auth configuration, sign-in and permission gates, readiness state, batch processing, history display data, and deletion behavior. | Flask test-client scenarios in `backend/test_server.py` |
| API | Request validation and response contracts for auth, status, batch, prediction, history, rate limit, and oversized upload cases. | Ten Flask route tests in `backend/test_server.py` |
| UI | Duplicate ID detection, accessible file chooser/drop target, sign-in/status/history landmarks, and same-origin route contract. Inline JavaScript syntax is checked separately with Node. | Three static contract tests in `tests/test_ui_contract.py`; `node --check` |
| End-to-end | Login, create a batch, submit a stubbed prediction, persist it to SQLite, finalize the batch, read summary/history, and delete the batch. | `test_analysis_batch_history_and_delete` |

## Latest run

Environment: Python 3.13.5; Node.js 24.15.0. No cache artifacts were written by pytest.

```text
python -m pytest -q -p no:cacheprovider
24 passed in 7.71s

node --check <extracted app/static/index.html inline script>
passed (exit 0)
```

The test suite uses the existing Flask test client and temporary SQLite databases. It does not download a model or contact a third-party service.

## Findings

- Research-core metrics and preprocessing checks pass.
- API tests cover anonymous access, local auth, role permission denial, missing/invalid/oversized uploads, login throttling, and history workflow behavior.
- The integration workflow confirms that history stores prediction summaries without returning the uploaded original filename or image payload.
- UI checks confirm source-level semantics and route wiring. They do not measure rendered layout, keyboard focus in a real browser, screen-reader output, or actual pointer interaction.

## Limits and remaining validation

- Real model inference was not run: this environment lacks PyTorch, torchvision, Pillow, and a compatible checkpoint. API prediction tests use a stub adapter, so they prove route shape and cleanup, not model correctness or clinical performance.
- A browser automation package is not installed. The UI was not exercised through real file selection, responsive viewports, a screen reader, or a full browser-based E2E run.
- Unit/system software checks do not establish diagnostic performance, clinical validity, representative usability, or readiness for deployment.

Before any hosted or clinical-facing use, run browser tests at desktop/tablet/mobile sizes, verify inference with an authorized compatible checkpoint, and perform the project's separate data-governance, security, accessibility, and research-validation reviews.
