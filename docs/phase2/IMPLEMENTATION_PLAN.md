# Phase 2 implementation baseline

Source documents: `CSP_39_Brief.pdf` and `MuniPermit-CSP39-Phase1.pdf`. Phase 1 contains 0–16 planning sections and outlines 17–20, not an implemented MVP.

## Sprint 1 — Submission (weeks 8–9)

- FR-01 applicant email verification and municipal/test staff roles (external SSO is not yet integrated).
- FR-02 validated property, zone A/B/C, floor limit, area and three protected drawings.
- FR-12 fee: max(50 JOD, 0.5 JOD per m²); external receipt reference, not online payment.
- FR-03 clerk-only payment verification and completeness check; precisely three department reviews.
- Evidence: API tests, screenshot(s), initial CI build and issue log.

## Sprint 2 — Parallel reviews (weeks 10–11)

- FR-04 independent departmental decisions; any reject blocks issuance.
- FR-05 elapsed active review intervals; day 25 reminder and day 30 escalation via scheduled job.
- FR-06 information request, pause/reply, 60-day lapse and clerk recheck.
- Evidence: simulated 12-active + 5-paused + 13-active = 25 review days; invalid transitions; role tests.

## Sprint 3 — Permits and deployment (weeks 12–13)

- FR-07 director issuance requires three approvals; generates numbered permit valid one year.
- FR-08 extension once by six months, expiration of unused permits.
- FR-09 applicant tracking and status.
- Should: FR-10 public register, FR-11 director analytics, FR-13 sequential annual numbers, FR-14 construction start, FR-16 audit log.
- Deferred: FR-15 GIS; no commercial permitting, real online payment or inspection.
- Evidence: end-to-end demonstration, fresh deployment, real CI and test reports, defect log, actual security/backup verification.

## Completion criteria (week 14)

All agreed Must acceptance cases demonstrated, backend statement coverage >=70%, no high/critical security findings, meaningful deployment and restore evidence. Until verified, these are targets, not results.

## Open decisions

Q01 calendar vs working days; Q02 conditional approvals; Q03 multi-department info requests; Q04 recheck after reply; Q05 start/expiry; Q06 simulated identity provider. Current provisional implementation of Q01 counts active 24-hour periods and Q02 treats conditional as an approving decision. The TA's decisions take precedence.
