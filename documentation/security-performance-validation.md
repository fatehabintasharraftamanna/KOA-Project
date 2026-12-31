# Security and Performance Validation

**Project:** Knee OA Analyzer local research interface  
**Validation date:** 2027-01-01  
**Scope:** Loopback Flask service, local history API, static browser interface, and project test suite.

## Summary

The existing suite passed after adding response hardening. The service is designed for a single researcher on the same machine and binds to `127.0.0.1`; this review does not establish production or clinical security. Pillow image I/O and OpenCV resizing passed a local smoke check. Real model speed and rendered desktop/tablet/mobile behavior could not be measured: importing PyTorch fails on this Windows environment because the installed wheel cannot load its native OpenMP dependency.

## Security checks

| Area | Evidence | Result / limit |
| --- | --- | --- |
| Login and authorization | Flask tests cover anonymous denial, configured login, the `analyze` permission, and missing auth configuration. | Pass. One configured researcher account; no hosted identity service. |
| Login throttling | Five failed attempts from one address trigger `429` with `Retry-After`. | Pass in the current process. The counter is in memory and does not coordinate multiple workers or survive a restart. |
| Upload request bounds | Tests cover missing files, unsupported extension/MIME, and requests exceeding the configured 20 MiB limit. | Pass at the route layer. MIME and filename are client-controlled; decoded image validation belongs to inference and was not exercised with the real adapter. |
| Temporary image cleanup | Stubbed route tests confirm removal after successful and invalid-image inference responses. | Pass for handled request completion. Abrupt process termination can leave an OS temp file behind. |
| History privacy and ownership | Integration test verifies owner-scoped deletion and that original filenames/image payloads are not returned in history. | Pass. Prediction summaries remain in local SQLite and are not encrypted by the application. Protect the Windows account and local database file. |
| Response headers | Automated route test checks `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, a restrictive `Permissions-Policy`, and `Cache-Control: no-store`. | Pass. These headers were added in this update. |
| Session transport | Session cookie is HttpOnly and SameSite=Lax. Secure cookies are disabled because the app uses local HTTP. | Suitable only for the documented loopback development use. Do not expose this server over a network or deploy it without HTTPS and a deployment security review. |
| Browser request forgery | SameSite=Lax and loopback binding reduce the current exposure. | No CSRF token or explicit Origin validation is implemented. Add and test one before a hosted or multi-user deployment. |
| Secrets | Password hash and session secret are read from `.env`; `.env` is ignored by Git. | Keep `.env` private and use a long random session secret. Never commit credentials or database files. |

## Performance and responsiveness checks

- The complete automated suite passed: **26 passed in 22.61 seconds**. This is a regression-suite duration, not an application latency benchmark; password-hash and test setup work contribute to it.
- Pillow 13.0.0 successfully wrote and verified a 224 × 224 PNG. OpenCV 5.1.0 resized a 32 × 32 image to 224 × 224.
- The UI source contains responsive rules at 850 px, 650 px, and 390 px, plus reduced-motion handling. No live browser viewport or device rendering was tested, so overlap and horizontal overflow remain unverified.
- The model adapter uses CPU inference and Grad-CAM. Its real cold-start, warm-request time, and memory use were not measured.
- PyTorch 2.16.0+cpu and torchvision 0.29.2+cpu are installed in the local virtual environment, but `import torch` fails while loading the native extension (`libomp140.x86_64.dll` is unavailable). Torchvision operations and real-image inference therefore remain blocked. The API integration tests use a stub inference adapter and do not claim model performance.

## Changes made

The Flask service now sets anti-sniffing, anti-framing, referrer, and permissions headers, and disables response caching. A route test asserts the headers on both the page and API response. No external service, analytics, or hosted storage was introduced.

## Follow-up validation

1. Resolve the Windows PyTorch native DLL dependency, then test decoded-image validation and run an authorized checkpoint through cold and warm prediction paths.
2. Measure latency and peak memory for representative image sizes and batch sizes on the target CPU; set an agreed target before optimizing model code.
3. Check the page in a browser at 390 px, 768 px, and 1280 px, including keyboard focus and horizontal overflow.
4. Add CSRF/Origin protection and durable, bounded login throttling before any hosted or multi-user deployment.
5. Review local SQLite access controls and backup handling on the target Windows account. Application-level encryption is not currently provided.

Run the existing suite with:

```powershell
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider
```
