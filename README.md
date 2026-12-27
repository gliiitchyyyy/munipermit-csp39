# MuniPermit — SE440 / CSP39

Building Permit Application & Review System for the academic municipal scenario. Source includes **React + TypeScript**, **Django REST Framework**, **PostgreSQL**, **Docker Compose** and verified automated workflows.

## Live academic demo

- [Application](https://munipermit-csp39.vercel.app) — Vercel frontend
- [Public permit API](https://munipermit-csp39-api.onrender.com/api/public/permits) — Render backend with Neon PostgreSQL

## Quick start (local demo)

```bash
docker compose up --build -d
docker compose exec backend python manage.py seed_demo
```

Open **http://localhost:3000**. To stop without erasing data: `docker compose down`.

Fictional demo accounts are created for local development only. Set a private `MUNIPERMIT_DEMO_PASSWORD` in your local environment before seeding them. Never deploy these accounts or credentials on the public Internet.

Optional pilot-scale **fictional** dataset:

```bash
docker compose exec backend python manage.py seed_pilot --count 500
```

This creates 500 synthetic cases, 12 synthetic reviewers, and demonstration dashboard metrics. It does **not** simulate an actual two-month municipal pilot; its document paths intentionally reference placeholders.

## Tests

```bash
docker compose exec backend pytest -q
docker compose exec backend python manage.py check
docker compose exec backend python manage.py maintenance
```

See GitHub Actions for automated PostgreSQL tests, TypeScript build and Docker full-stack HTTP smoke; release QA successfully executed a 500-case synthetic metrics check, PostgreSQL and protected-file restore drill, and a read-only 200-virtual-user test (p95 250 ms / 0 failures) on GitHub Actions; real mixed workload and production testing remain pending.

## Workflow

1. Applicant verifies email, submits address/zone/floors/area and three private documents.
2. Fee computed as max(50 JOD, 0.5 x floor area). Applicant records receipt reference; clerk verifies and checks completeness.
3. Exactly three independent zoning, structural and fire reviews open atomically.
4. Approve, approve with conditions, reject or request information. Request pauses clock; reply requires clerk recheck; 60-day lapse if unanswered.
5. Day-25 reminder and day-30 director escalation from accumulated active days.
6. Director can issue a numbered permit only after three approvals; service transaction and PostgreSQL trigger enforce the rule. One-year expiry and one six-month extension.
7. Public register excludes applicant personal details. Applicant tracking, audit records, dashboard and bilingual (core) UI are included.

## Documentation

- `CSP_39_Brief.pdf` — official academic requirements.
- `MuniPermit-CSP39-Phase1.pdf` — historical planning baseline, not proof of an implemented MVP.
- `docs/phase2/PROJECT_STATUS.md` — evidence and actual project status.
- `docs/phase2/IMPLEMENTATION_PLAN.md` — three-sprint scope mapping.
- `docs/phase2/PMP_17_Implementation_and_Deployment.md` through `PMP_20_Monitoring_Control_and_Closure.md`.
- `docs/phase2/TEST_EVIDENCE.md`, `RELEASE_CHECKLIST.md`, `SECURITY_AND_ACCESSIBILITY_QA.md`.
- `docs/phase2/USER_GUIDE_EN_AR.md`, `DISCUSSION_GUIDE.md`, `ACADEMIC_INTEGRITY.md`.
- `docs/phase2/CONTRIBUTION_RECORD.md` — named code/documentation contribution record.

## Safety, integrity and limitations

**Not production-ready.** Municipal staff OIDC SSO, live land-registry integration, real SMTP, full OWASP/WCAG reviews, mixed-workload load validation, long-term backup evidence and real operating uptime remain pending. Academic HTTPS hosting, a synthetic read-only load test and a restore drill are documented separately. Docker Compose uses local demonstration defaults. Deploy only after removing demo accounts, setting strong secrets, privacy-safe storage and independent review.

See the [academic integrity appendix](docs/phase2/ACADEMIC_INTEGRITY.md) for the tool disclosure required by the course brief. Report actual contributions and verified evidence only.

## Named contribution record

The current code/documentation handover is recorded for **Eng. Mohammad Twait**
(`mo.twait205@gmail.com`, `+962 79 150 1269`). This identifies the person
responsible for reviewing and presenting the accepted Phase 2 source changes;
it does not replace the repository history or invent contributions by any other
team member. See `docs/phase2/CONTRIBUTION_RECORD.md` for the scope of the handover.
