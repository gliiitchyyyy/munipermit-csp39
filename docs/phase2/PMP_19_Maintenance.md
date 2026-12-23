# 19. Maintenance Plan

**Status:** Proposed planning baseline. No post-go-live incidents or real operational maintenance measurements are available.

## 19.1 Maintenance types

- **Corrective:** Fix defects in validation, review clock, permit expiry and access control.
- **Adaptive:** Update integration interfaces or municipal regulations after sponsor-approved change.
- **Perfective:** Improve response time, usability, bilingual design and dashboard performance.
- **Preventive:** Dependency/security upgrades, database housekeeping and backup recovery drills.

## 19.2 Change/release process

Record an issue with requirement ID and failing test. Reproduce the defect, implement a small fix on a feature branch, add regression tests, obtain another contributor's review, run CI, record a change request if baseline rules change, and deploy a tagged revision with a rollback plan. Freeze risky changes during permit issuance peak periods.

## 19.3 Cadence and priority

Monthly dependency/security patch review and quarterly enhancement planning are proposed. Emergency security/issuance fixes override normal cadence. Production releases require service owner approval. Known issues and technical debt must be tracked explicitly.

## 19.4 Annual resource estimation

Phase 1 assumes **800 JOD/year** running support (2 h/week × 50 weeks × 8 JOD/h), but this is a classroom business-case assumption, not measured operating expenditure. Revise it after real pilot incidents, hosting/backup quotes, support workload and retention requirements become known.

## 19.5 Current technical debt / pending work

- Staff municipal SSO and live land registry adapter.
- Production email delivery and scheduler infrastructure.
- Comprehensive API ownership/security negative cases and threat review.
- Bilingual UI, WCAG audits, browser matrix and usability tests.
- Performance/load measurements, retention/backup/restore evidence.
- Sponsor clarification of review-day and conditional-approval semantics.


## 19.6 Staging deployment follow-up

Known online deployment tasks: connect and configure Vercel/Render/Neon; verify SSL Postgres; configure restricted document storage; secure transactional email; automate hourly maintenance on a platform that supports scheduling; add live health alerts; perform a production-like restore; ensure consent and retention compliance. Stage-only fictional accounts must have a private password and an explicit opt-in rather than exposing published default credentials.
