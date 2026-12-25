# 20. Monitoring, Control and Closure

**Status:** Draft based on planned baseline and confirmed repository actions. No sponsor acceptance has been recorded.

## 20.1 Scope and schedule tracking

Baseline from Phase 1: 14 weeks, 560 person-hours, three implementation sprints (weeks 8–9 / 10–11 / 12–13), week-14 acceptance and final PMP. The current source repository includes initial implementation and CI checks. The academic sprint weeks are a *planned timeline*; do not invent dates or status meetings to imply the team followed it historically.

Maintain: product backlog with FR IDs, accepted work, sprint status, risk register, issue/defect log, change-request list, and a separate acceptance matrix with test results tied to commit hashes.

## 20.2 Earned value rules and classroom financial baseline

| Value | Planned figure (JOD) |
|---|---:|
| BAC — cost performance baseline | 6,160 |
| Management reserve | 280 |
| Total nominal budget | 6,440 |

PV = planned value of scheduled accepted work; EV = baseline budget value of actually accepted work; AC = imputed actual effort cost (not cash expense). CPI=EV/AC, SPI=EV/PV, CV=EV−AC, SV=EV−PV. Real PV, EV, AC and EAC cannot be calculated truthfully until actual work logs, acceptance decisions and reporting date are reconciled.

Phase 1's worked example PV=3,600 / EV=3,300 / AC=3,450 is hypothetical and **must not be represented as actual Phase 2 performance**.

## 20.3 Current change register

| Change | Status | Impact |
|---|---|---|
| Initial Django/React/PostgreSQL implementation | Implemented and merged on `main` | Must verify scope and non-functional requirements |
| Test-only staff identity provision (no municipal SSO) | Provisional / pending TA | Affects FR-01 and NFR-03 |
| Calendar active-day clock, conditional approvals considered approving | Provisional / pending TA | Affects FR-04/05/07 and acceptance tests |

## 20.4 Evidence records

Code, migrations, tests and CI configuration exist on `main`; actual GitHub Actions test execution is recorded under `TEST_EVIDENCE.md` with run URLs and commits. A successful CI build alone is not evidence of accessibility, security compliance or sponsor approval.

## 20.5 Closure and lessons learned (pending)

Closure package: complete PMP 0–20, architecture evidence, release tag, passing test report, load/security/accessibility findings, deployed demo URL and smoke tests, support handover, risk/issue/change logs, lessons learned, contribution evidence, and TA signature. Lessons must reflect actual implementation and group feedback; do not invent stakeholder interviews, meetings, peer reviews or sponsor decisions.


## 20.6 Verified deployment-preparation increment (24 December 2026)

A configuration increment added split-host deployment settings without replacing the core Django/React/PostgreSQL application. The verified `main` commit `edbb2bc729a5671d3dad67e0c097dd17b248ef3d` passed **37 backend tests, 85.58% application-code coverage and frontend checks/build**. The public demonstration URLs were smoke-tested on 25 December 2026. No sponsor approval, long-term production metrics or pilot operation is recorded.
