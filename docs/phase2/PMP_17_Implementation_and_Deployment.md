# 17. Implementation and Deployment Plan — Phase 2

**Status:** Development implementation recorded. Actual public deployment and sponsor pilot acceptance pending.

## 17.1 Environments and deployment architecture

Development uses a React TypeScript UI, Django REST API, PostgreSQL database, and a restricted file directory. The repository includes Dockerfiles and docker-compose.yml for reproducible local execution. The frontend dev proxy routes /api to Django. The DB service has a health check. Database tables are versioned by Django migration 0001_initial.

A local test environment is separate from the two-month post-project municipal pilot in one district. Do not claim the pilot is performed by running Docker locally. A public/cloud deployment requires HTTPS, production hosting configuration, SSO integration, protected document storage, backup policy, operational monitoring, and formal approval.

## 17.2 Deployment procedure (local demonstration)

1. Review repository and environment: `docker compose config`.
2. Create local services: `docker compose up --build -d`.
3. Inspect service health: `docker compose ps`.
4. Migrations run automatically in the backend startup command; check `docker compose logs backend`.
5. Optionally seed **fictional local-only** demo accounts using `docker compose exec backend python manage.py seed_demo`.
6. Run `docker compose exec backend pytest -q` and `docker compose exec backend python manage.py check`.
7. Open `http://localhost:3000` locally, perform applicant submission, receipt verification, 3 department decisions, director issuance, and verify the public projection.

These are reproduction instructions, **not a record of completed deployment**.

## 17.3 Data and integrations

- Seeded sample zones: A=4 floors, B=3, C=2. Synthetic application data only; never use genuine ownership deeds.
- Email verification uses Django email transport. In development it writes verification URLs to console; production must use approved SMTP with protected delivery.
- Municipal identity (OIDC) and land registry are not yet integrated; replacement by simulation requires TA approval.
- Drawing files are stored outside database rows, with database file references; access must remain authorized and private.

## 17.4 Acceptance / go-no-go checklist

- [ ] All agreed Must acceptance scenarios completed with actual evidence.
- [ ] Backend test coverage >=70% recorded and checked.
- [ ] 200-concurrent-user p95 <2 seconds measured with Locust.
- [ ] OWASP Top 10 review complete; zero unresolved High/Critical findings.
- [ ] Arabic/English accessibility and WCAG 2.1 AA audit complete.
- [ ] HTTPS and external staff SSO verified, or sponsor-approved substitution.
- [ ] Database/file backup restored in a documented drill.
- [ ] Deployment and rollback exercised.
- [ ] Sponsor/TA decision and sign-off recorded.

## 17.5 Rollback and pilot

Before deployment, tag the tested commit, back up the database and file store, capture migration version, record environment settings without secrets. On failure, stop writes, restore matching application/database/file versions, run smoke tests, document the incident, and obtain go/no-go decision. Two-month one-district pilot, clerk/reviewer training and citywide expansion recommendation are future plans, not current facts.


## 17.6 Online-hosting implementation status (24 December 2026)

Deployment configuration was committed to `phase2/mvp`: Vercel Vite static frontend, Render Docker/Gunicorn Django backend and Neon SSL PostgreSQL via `DATABASE_URL`. Environment-specific CORS, allowed hosts, a dedicated `FRONTEND_URL`, HTTPS security flags, static handling, optional private S3-compatible file storage and an opt-in fictional stage-account bootstrap are implemented. A production configuration test suite and GitHub Actions run validate the preparation (run [51464833387](https://github.com/gliiitchyyyy/munipermit-csp39/actions/runs/51464833387): 33 backend tests passed with 85.39% application-code coverage, frontend build passed). This **does not mean that hosting has been provisioned**.

Actual Vercel / Render / Neon account connection, resource creation, database initialization, persisted file storage, public hostname setup, deployed smoke tests and an online demonstration URL remain **blocked by missing hosting-provider authorization**. Cloudflare's connected account reported that R2 is not enabled; no paid product was activated. To avoid losing private drawings on Render's ephemeral free disk, enable persistent object storage before uploading real documents. For a strictly fictional rehearsal only, `ALLOW_EPHEMERAL_DEMO_FILES=1` is an explicit nonpersistent fallback. Never call this a production solution.

The proposed three-provider deployment requires recording actual service IDs, deployed commit, environment variables (names only, never secrets), first migration logs, HTTPS checks, user-flow traces and rollback evidence after the provider accounts are connected.
