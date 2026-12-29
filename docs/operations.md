# Operations Foundation

## Runtime Prerequisites

- Node.js 20 or newer for the BuildIQ preview glue and Vite frontend.
- Python 3.11 or newer for Django.
- Python dependencies are declared in `backend/requirements.txt`.
- Managed PostgreSQL is configured with `DATABASE_URL`. Local preview and smoke checks fall back to `backend/local.sqlite3` when `DATABASE_URL` is absent.

## Preview

`buildiq.preview.json` declares a Node backend process in `backend/` and a React process in `frontend/`. `backend/npm start` launches Django on the preview-provided `PORT`, forwards termination signals, and exits with the Django child process. `frontend/npm dev` proxies relative `/api/...` requests to the backend origin through Vite server-side proxy configuration, so browser code never calls an external provider directly.

## Environments

- Local development may use the SQLite fallback and synthetic records only.
- Shared non-production uses isolated PostgreSQL databases and sandbox provider credentials with synthetic multi-branch data.
- Production is a single approved live branch until the pilot expands by approved scope change.

## Security And Recovery

Use managed secrets for credentials, TLS for service/database transport, managed encryption at rest, and managed PostgreSQL point-in-time recovery. Restores must land in isolated infrastructure first; payment markers and outbox/job state must be reconciled before outbound provider work resumes.

Telemetry must exclude card data, QR contents, invitations, credentials, and unnecessary personal data. Retention and expiry jobs must honor approved retention windows and legal or operational holds. Launch evidence includes dependency scanning, build and validation gate results, recovery rehearsal evidence, and confirmation that live provider credentials are isolated from shared environments. No service-level objective thresholds are defined here.

