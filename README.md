# MuniPermit — CSP39 / SE440

Academic MVP of the Building Permit Application and Review System. Phase 1 was planning, Phase 2 is implementation and evidence. The system uses **React + TypeScript**, **Django REST Framework**, **PostgreSQL**, and **Docker Compose**.

## Run locally

1. Install Docker Desktop and Docker Compose.
2. For local development: `docker compose up --build -d`.
3. Initialize fictional demonstration accounts: `docker compose exec backend python manage.py seed_demo`.
4. Open **http://localhost:3000**. Backend API: **http://localhost:8000/api/**.

The demo creates seven fictional accounts named `demo_applicant`, `demo_clerk`, `demo_zoning`, `demo_structural`, `demo_fire`, `demo_director`, and `demo_admin` with initial password `DemoPass!2026`. **Demo only**. Do not deploy these credentials. For real deployment supply `DJANGO_DEBUG=0`, a unique strong `DJANGO_SECRET_KEY`, a secure database password and HTTPS reverse proxy; the current compose file is **not production-ready**.

### Test

```bash
docker compose exec backend pytest -q
docker compose exec backend python manage.py check
docker compose exec backend python manage.py maintenance
```

## Workflow

1. Applicant submits zoning data and three documents; server calculates fee.
2. Applicant records an external payment receipt; clerk verifies and passes completeness.
3. Django atomically opens parallel zoning, structural and fire reviews.
4. Reviewers independently approve, conditionally approve, reject, or request information (clock paused); rejection blocks issuance.
5. On three approving decisions, director may issue one numbered permit. Expiry is one year; one six-month extension is supported for valid unstarted permits.
6. Scheduled maintenance handles day-25/30 notifications, information lapses and expiry.
7. Public register lists non-personal fields only.

*Not implemented for production:* real municipal SSO, live identity/land integrations, automated email delivery, production security hardening, certified backup/restore, 200-user load verification, bilingual WCAG audit, official sponsor acceptance and a real two-month municipal pilot. No claims of completion are made for these items.

## Repository structure

```
backend/     Django models, API, business services, tests
frontend/    React/TypeScript interface
docs/        Original official CSP39 brief and Phase 1 document
.github/     CI workflow
docker-compose.yml
```

## Academic integrity

The phase-2 source was initially scaffolded with ChatGPT assistance. Real contributions, tests, project decisions, revisions and authorship must be accurately attributed. Do not fabricate commits or attendance. See `docs/phase2/AI_USE.md`.

## Policy decisions awaiting TA confirmation

- Q01: working vs calendar days for review clock
- Q02: whether conditional approval counts toward three-approval gate
- Q03/Q04: overlapping information requests and clerk recheck
- Q05: construction-start effect on expiry
- Q06: whether test identity/land adapters are acceptable

This prototype currently uses elapsed 24-hour active intervals; policy must be confirmed before sponsor acceptance.
