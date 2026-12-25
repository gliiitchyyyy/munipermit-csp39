# Phase 2 test evidence — 25 December 2026

**All outcomes below are taken from actual GitHub Actions runs, not hypothetical reports.**

| ID | Scope | Observed evidence | Outcome |
|---|---|---|---|
| CI-01 | Django, migrations and automated backend tests | [GitHub Actions run 51482094333](https://github.com/gliiitchyyyy/munipermit-csp39/actions/runs/51482094333), merge commit `edbb2bc729a5671d3dad67e0c097dd17b248ef3d` | **37/37 passed** |
| CI-02 | Backend statement coverage excluding tests/migrations | Same run and commit | **85.58%**, exceeds NFR-08 target of 70% |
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


## Live demonstration smoke — 25 December 2026

The Vercel frontend `https://munipermit-csp39.vercel.app` loaded successfully, the Arabic/English toggle worked, and the public register displayed the seeded fictional permit. The Render API `https://munipermit-csp39-api.onrender.com/api/public/permits` returned HTTP 200 JSON.

The hosted demonstration is not evidence of municipal production acceptance, long-term uptime, live SSO, formal security certification or daily operational backups.
