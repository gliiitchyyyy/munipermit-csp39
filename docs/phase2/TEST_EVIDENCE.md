# Phase 2 test evidence — 23 December 2026

**All outcomes below are taken from actual GitHub Actions runs, not hypothetical reports.**

| ID | Scope | Observed evidence | Outcome |
|---|---|---|---|
| CI-01 | Django, migrations and 28 automated backend tests | [GitHub Actions run 51393497623](https://github.com/gliiitchyyyy/munipermit-csp39/actions/runs/51393497623), code commit `5558132f523b4ef044ec5daea374e4833d33874d` | **28/28 passed** |
| CI-02 | Backend statement coverage excluding tests/migrations | Same run and commit | **85.39%**, exceeds NFR-08 target of 70% |
| CI-03 | TypeScript check and Vite React build | Same run | **Passed** |
| E2E-01 | Docker Compose PostgreSQL/Django/React startup, HTTP applicant-to-director issue workflow and privacy checks | [Run 51392302952](https://github.com/gliiitchyyyy/munipermit-csp39/actions/runs/51392302952) | **Passed** |
| PILOT-01 | 500 fictional applications plus initial 1 test case, 12 reviewer accounts, director metrics | [Extended QA run 51393497570](https://github.com/gliiitchyyyy/munipermit-csp39/actions/runs/51393497570) | **Passed; 501 cases, average 14.2 active review days** |
| RESTORE-01 | PostgreSQL dump to isolated restoration database; private-document archive restored and hashes checked | Same extended QA run | **Passed; 501 rows and 3 protected files** |
| PERF-01 baseline | 200 virtual read-only users, public register/home page, 45 s | [First extended QA run 51392817514](https://github.com/gliiitchyyyy/munipermit-csp39/actions/runs/51392817514) | **Failed p95 requirement: 7,600 ms; 1,208 requests, 0 errors** |
| PERF-01 fix | Select-related ORM query removes one query per public permit (N+1) | `backend/permits/views.py` and constant-query regression test | **Implemented and CI passed** |
| PERF-01 retest | 200 virtual read-only users, public register/home page, 45 s | [Extended QA run 51393497570](https://github.com/gliiitchyyyy/munipermit-csp39/actions/runs/51393497570) | **Passed: 4,243 requests, p95 250 ms, 0 HTTP failures** |

**Interpretation:** The read-only synthetic load meets p95 <2 s on the GitHub-hosted test environment; a mixed real-world workload is not yet proven. The restoration rehearsal proves a disposable test backup can be restored, not that production daily offsite backups are configured.

## Still pending for formal release

- Municipal staff SSO or explicit TA-approved test identity adapter (FR-01/NFR-03).
- Full OWASP Top 10 security assessment with no unresolved High/Critical findings (NFR-04).
- Complete Arabic/English UI accessibility audit, WCAG 2.1 AA and four-browser testing (NFR-06/07).
- Real 5-participant usability test demonstrating complete submission under 10 minutes (OBJ-1).
- Production HTTPS deployment, 99.5% uptime observation and operational daily backup service (NFR-02/09).
- Full two-month district pilot, training and sponsor acceptance.
- TA's written decisions on Q01-Q06; true team contribution evidence and review.

No claims of formal sponsor approval, a completed pilot, or independent security certification are made.


## CI-Online-Preparation — 24 December 2026

Source commit `648f14fe161d4559c7f108744498cbb1859dc686`: [GitHub Actions run 51464833387](https://github.com/gliiitchyyyy/munipermit-csp39/actions/runs/51464833387) completed with **33 passing backend tests**, **85.39% backend application-code coverage**, and **passing React TypeScript/Vite checks**. Tests cover production configuration and private, opt-in fictional stage account bootstrap.

**Deployment evidence:** Not yet established. No live Vercel URL, Render service instance or Neon database has been created in connected hosting accounts. A passing CI job is not a public deployment test.
