# Phase 2 test evidence register

Record **actual results only**. The CI report is a reproducible execution reference, not a substitute for the full required acceptance, security, performance and usability evidence.

| Evidence ID | Evidence | Source | Result |
|---|---|---|---|
| CI-01 | Django system check / migration drift / PostgreSQL migrations / pytest | [GitHub Actions run 51389219746](https://github.com/gliiitchyyyy/munipermit-csp39/actions/runs/51389219746), source commit `44c6add8e988e6ff25578780e8c8f2f1dff8c52e` | Workflow job concluded success |
| CI-02 | TypeScript check and Vite build | Same run and source commit | Workflow job concluded success |
| REG-01 | Applicant file/zone validation, foreign ownership, public register | `backend/permits/tests/test_api.py` | Automated as part of pytest; see CI-01 |
| REG-02 | Receipt gate, three reviews, rejection, clock pause/restart, lapse and expiry | `backend/permits/tests/test_workflow.py` | Automated as part of pytest; see CI-01 |
| NFR-01 | 200 virtual users, p95 <2 seconds | Not executed | Pending |
| NFR-02 | Operating-window 99.5% uptime | Not measured | Pending |
| NFR-03/04 | Municipal SSO and OWASP security checklist | Not fully executed | Pending |
| NFR-05 | Privacy and file-access security review | Partial unit/API checks only | Pending full verification |
| NFR-06/07 | Arabic/English WCAG audit, 4 browsers | Not executed | Pending |
| NFR-08 | 70% backend statement coverage threshold | pytest-cov included, numeric threshold not yet independently recorded | Pending threshold confirmation |
| NFR-09 | Backup/restore drill | Not executed | Pending |
| NFR-10 | One-command fresh environment deployment | Compose files written; full local deployment not independently recorded | Pending |

**Important:** CI-01 and CI-02 are results for a specific commit. Later commits must pass their own checks; do not apply these successful results to unverified revisions.
