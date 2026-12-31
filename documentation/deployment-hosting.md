# Deployment and Hosting Plan

**Status:** Prepared configuration; no public deployment has been created.  
**Target:** Single researcher, institution-controlled host, private access preferred.  
**Validation date:** 2027-01-01

## Readiness decision

This repository is a localhost research prototype. The application uses one configured researcher account, local SQLite summaries, a CPU PyTorch model, and temporary image uploads. It is not ready to expose to the public internet or to support clinical use. No domain, hosting account, data-governance approval, or production model/runtime has been supplied. Therefore this change prepares a repeatable deployment path without registering a domain or creating a public server.

**Gate before any real host:** resolve the PyTorch Windows native-DLL failure observed locally, verify the platform-specific model wheel and authorized checkpoint on the target host, close the outstanding CSRF/Origin protection gap, choose an access policy, and complete institutional/privacy review for uploaded radiographs and retained summaries.

## Proposed deployment shape

For the present single-user scope, use one institution-managed VM or workstation server behind an HTTPS reverse proxy. Restrict access to the institution VPN or approved researcher network. The proxy owns the domain and TLS certificate; Waitress serves the Flask WSGI app on loopback only. Keep SQLite and the authorized checkpoint on protected persistent storage on the same host.

```mermaid
flowchart LR
    User[Authorized researcher]
    DNS[Approved DNS name]
    TLS[Caddy reverse proxy<br/>ports 80 and 443]
    App[Waitress + Flask<br/>127.0.0.1:8080]
    Model[Authorized checkpoint<br/>read-only file]
    DB[SQLite history<br/>private persistent volume]
    User --> DNS --> TLS --> App
    App --> Model
    App --> DB
```

The checked-in [Caddy example](../deployment/Caddyfile.example) uses a placeholder only. Set the approved real hostname before use. Caddy can provision and renew publicly trusted certificates and redirect HTTP to HTTPS when DNS points to the host and ports 80/443 reach Caddy. It also supports internal/local certificates, but browsers must trust its local CA. [Caddy automatic HTTPS](https://caddyserver.com/docs/automatic-https)

## Domain and DNS

1. The project owner or institution selects and registers a domain with its approved registrar. The registrar, domain, DNS owner, renewal contact, and budget are not yet specified.
2. Create the institution-approved `A` record and, only if IPv6 is actually routed, an `AAAA` record for the deployment host. Do not publish a public record until network exposure has been approved.
3. Keep DNS administration and registrar recovery under the institution/project owner, enable registrar MFA, and document account recovery and expiration reminders.
4. Use an internal DNS name instead of a public registration if the service will only be reachable through a VPN or institutional network.

## Server and application configuration

The Flask built-in development server must not be used for production. Flask recommends a production WSGI server; Waitress supports Windows directly and can bind to loopback behind a reverse proxy. [Flask deployment guide](https://flask.palletsprojects.com/en/stable/deploying/), [Flask Waitress guide](https://flask.palletsprojects.com/en/stable/deploying/waitress/)

The deployment dependency set is `requirements-deploy.txt`. After creating the production virtual environment, install the platform-compatible PyTorch build using the [official selector](https://pytorch.org/get-started/locally/) and verify `import torch` before starting the service. The locally installed Windows CPU wheel currently fails to import because `libomp140.x86_64.dll` is missing.

From the `backend/` directory, run the WSGI app on loopback:

```powershell
..\.venv\Scripts\waitress-serve.exe --listen=127.0.0.1:8080 --threads=1 server:app
```

Use one worker thread initially because the model is loaded lazily into process memory and no concurrent-inference benchmark has been run. Keep Waitress inaccessible from the network; only the reverse proxy should accept inbound requests. Run both services under a dedicated, non-administrator OS account. Allow the app to read its model and write only its configured SQLite directory and approved temporary storage.

Set these values in the service's protected environment or secret store, not in Git:

```text
KOA_APP_USERNAME=<approved researcher account>
KOA_APP_PASSWORD_HASH=<Werkzeug password hash>
KOA_SESSION_SECRET=<long random secret>
KOA_COOKIE_SECURE=true
KOA_WEIGHTS=<absolute path to approved checkpoint>
KOA_DATABASE_PATH=<private persistent path>/koa_history.sqlite3
```

`KOA_COOKIE_SECURE` now controls Flask's Secure cookie setting; it defaults to false for local HTTP development and must be true behind HTTPS. `SESSION_COOKIE_HTTPONLY` and `SameSite=Lax` remain enabled. Never copy the local `.env`, checkpoint, database, dataset, or generated results into a public image/repository.

## TLS and firewall

- Put Caddy on the public-facing edge and proxy to `127.0.0.1:8080`; do not open port 8080 in the firewall.
- For public ACME validation, point DNS at the correct host and route port 80/443 to Caddy. Caddy manages certificate acquisition, HTTPS redirect, and renewals. [Caddy HTTPS quick start](https://caddyserver.com/docs/quick-starts/https)
- For internal-only access, use institutional PKI or an approved internal CA. Caddy's local CA is only trusted by clients where that CA is installed; it is not a publicly trusted certificate.
- Keep Caddy's certificate/data directory persistent and protected so renewal state survives restarts. Restrict inbound traffic to the chosen VPN/network policy where possible.
- Confirm that HTTPS succeeds, HTTP redirects to HTTPS, the certificate hostname and chain validate, and `Set-Cookie` includes `Secure` on the HTTPS deployment.

## Data, backups, monitoring, and recovery

- The application stores prediction summaries in SQLite; it does not store uploaded images or original filenames in history. Treat grades and probabilities as sensitive research data. SQLite is not encrypted by this application.
- Use an encrypted, access-restricted volume and encrypted backups with an owner, retention period, restore test, and deletion procedure approved by the institution.
- Keep application logs free of image bytes, filenames, credentials, cookies, and prediction payloads. Monitor service health, disk capacity, memory, error rate, backup success, certificate renewal, and dependency/security updates.
- Deploy an immutable source revision. Smoke-check login, auth status, upload rejection paths, history access, and HTTPS headers before accepting new work. Keep the last known-good revision and a tested rollback procedure.
- Because one SQLite file is used, do not add multiple app replicas or shared hosting until persistence is migrated to a managed relational database and concurrency/ownership tests are repeated.

## Release checklist

| Gate | State |
| --- | --- |
| Domain/provider and billing owner selected | Pending owner decision |
| Institutional hosting/access policy and image-data approval | Pending review |
| Target Python/PyTorch/torchvision runtime imports and model inference passes | Blocked by local Windows DLL issue; must verify again on target platform |
| CSRF/Origin protection for state-changing requests | Not implemented; required before network exposure |
| Strong secret, hashed account credential, secure cookie, private DB/model paths | Configuration documented; not configured on a host |
| Waitress plus HTTPS reverse proxy and certificate | Example prepared; not installed or externally tested |
| Browser, upload, restore, load, and rollback checks | Not run on a production-like host |

## Sources

- [Flask deployment options](https://flask.palletsprojects.com/en/stable/deploying/)
- [Flask deployment with Waitress](https://flask.palletsprojects.com/en/stable/deploying/waitress/)
- [Caddy automatic HTTPS](https://caddyserver.com/docs/automatic-https)
- [Caddy reverse proxy quick start](https://caddyserver.com/docs/quick-starts/reverse-proxy)
- [Let's Encrypt challenge types](https://letsencrypt.org/docs/challenge-types/)
