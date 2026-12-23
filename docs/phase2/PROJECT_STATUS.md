# MuniPermit Phase 2 source status — 23 December 2026

This file is the single current project-control entry point. It is an engineering status, **not** a retroactive declaration of 14 weeks of team work.

- Repository: https://github.com/gliiitchyyyy/munipermit-csp39
- Development source: `phase2/mvp`; unmerged draft PR #1.
- Completed core implementation: Accounts (simulated staff), applications and documents, zoning/fees/receipt, completeness, independent departmental review, information request/pause/restart/lapse, day-25/30 scheduler, permit issuance/expiry/extension, public register, metrics and audit.
- Verified backend: 28 passing tests and 85.39% application-only statement coverage on `5558132f523b4ef044ec5daea374e4833d33874d` (CI run 51393497623).
- Verified Docker HTTP smoke on earlier source: run 51392302952, including complete permit issue/extension and protected public projection.
- 500 synthetic applications and 12 reviewers: seed command available and sample-size unit verification executed. Seed is not evidence of a municipal pilot.
- Extended QA: 500 fictional application seed, 501-case director analytics and protected-file/PostgreSQL restore passed. A first 200-VU load failed at p95=7,600 ms; an N+1 query fix reduced the retested read-only p95 to 250 ms over 4,243 requests with no errors (run 51393497570). See TEST_EVIDENCE.md and PERFORMANCE_FINDING.md.
- Report: original Part 1 plus working Phase 2 17-20 supplement. PDF working draft available through the ChatGPT conversation in which it was generated; repository currently holds textual plans.
- Outstanding: municipal SSO or sponsor-approved adapter, full security/accessibility/cross-browser audits, cloud deployment and uptime proof, TA clarification of policy assumptions, review by real group members, signoff and handover.

For honest project presentation, cite exact GitHub Actions runs instead of stating all release requirements have been met.
