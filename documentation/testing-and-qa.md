# Testing and Quality Assurance

**Scope:** Research core, private SQLite layer, Flask API, static browser interface, and the API-to-database workflow. This report records checks that ran locally and the limits of this environment.

## Test matrix

| Test level | Coverage | Automated evidence |
| --- | --- | --- |
| Unit | Research metrics, ordinal/task mapping, image scanning/preprocessing, class weighting, database input and record validation. | `tests/test_core.py`, `backend/test_database.py` |
| Integration | Database migrations and idempotence; ownership and cascading deletion; Flask routes backed by temporary SQLite; inference adapter replaced with a deterministic stub. | `backend/test_database.py`, `backend/test_server.py` |
| System | Local auth configuration, sign-in and permission gates, readiness state, batch processing, history display data, and deletion behavior. | Flask test-client scenarios in `backend/test_server.py` |
| API | Request validation and response contracts for auth, status, batch, prediction, history, rate limit, secure-cookie configuration, and oversized upload cases. | Eleven Flask route tests in `backend/test_server.py` |
| UI | Duplicate ID detection, accessible file chooser/drop target, sign-in/status/history landmarks, same-origin route contract, and responsive breakpoint/reduced-motion source rules. Inline JavaScript syntax is checked separately with Node. | Four static contract tests in `tests/test_ui_contract.py`; `node --check` |
| End-to-end | Login, create a batch, submit a stubbed prediction, persist it to SQLite, finalize the batch, read summary/history, and delete the batch. | `test_analysis_batch_history_and_delete` |

## Latest run

Environment: Python 3.13.5; Node.js 24.15.0; local virtual environment with pytest, Pillow, OpenCV, and installed PyTorch/torchvision wheels. PyTorch native import is currently blocked by a missing Windows OpenMP DLL.

```text
python -m pytest -q -p no:cacheprovider
26 passed in 22.61s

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

- Pillow 13.0.0 PNG write/verify and OpenCV 5.1.0 resize smoke checks passed. PyTorch 2.16.0+cpu and torchvision 0.29.2+cpu are installed, but `import torch` fails because the Windows native extension cannot find `libomp140.x86_64.dll`. Torchvision operations and real model inference were not run. API prediction tests use a stub adapter, so they prove route shape and cleanup, not model correctness or clinical performance.
- A browser automation package is not installed. The UI was not exercised through real file selection, responsive viewports, a screen reader, or a full browser-based E2E run.
- Security response-header assertions now cover anti-sniffing, anti-framing, referrer policy, permissions policy, and no-store caching. The service remains a loopback-only prototype; see the [Security and Performance Validation report](security-performance-validation.md) for security boundaries and unmeasured performance work.
- Unit/system software checks do not establish diagnostic performance, clinical validity, representative usability, or readiness for deployment.

Before any hosted or clinical-facing use, run browser tests at desktop/tablet/mobile sizes, verify inference with an authorized compatible checkpoint, and perform the project's separate data-governance, security, accessibility, and research-validation reviews.
