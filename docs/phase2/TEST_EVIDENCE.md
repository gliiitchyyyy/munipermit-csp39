# Phase 2 verification record (as of 23 December 2026)

**Evidence must be associated with a commit and real tool output.**

| Evidence | Verified result | Link |
|---|---|---|
| First Phase 2 full CI | Backend + frontend success; 16 tests passed | https://github.com/gliiitchyyyy/munipermit-csp39/actions/runs/51389706880 |
| Expanded full API and privacy tests | Backend + frontend success; **25 tests passed**; reported **88%** before excluding test files | https://github.com/gliiitchyyyy/munipermit-csp39/actions/runs/51391545081 |
| Real application-only statement coverage | Changed coverage config to exclude tests and migrations; threshold >=70% must pass in a newer run | Pending run after this commit |
| Accessibility review / Arabic UI | Core dual-language/RTL components implemented, but not independently WCAG audited | Pending |
| 200-concurrent-user latency (p95 <2 s) | Not executed | Pending |
| Municipal staff SSO | Fictional demo staff accounts; genuine OIDC not integrated | Pending TA decision |
| Production security OWASP checklist | Negative API tests include permissions and private file access; no full assessment | Pending |
| Backups and recovery drill | Plan exists; restore not executed | Pending |
| Hosted pilot + 99.5% measured uptime | Not deployed to public hosting; 2-month pilot not conducted | Pending |
| Sponsor sign-off and closure | Not received | Pending |

Status text must be amended when a new CI completes; the figures above refer only to the linked historical runs.

## How to reproduce

Local build: `docker compose up --build -d`; `docker compose exec backend python manage.py seed_demo`; `docker compose exec backend pytest -q`; visit `http://localhost:3000`. Production deployment must first address the documented security gaps.

An overall passing CI is not evidence that every NFR target is satisfied.
