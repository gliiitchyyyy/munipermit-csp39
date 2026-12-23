# MuniPermit Phase 2 source status — 23 December 2026

This file is the single current project-control entry point. It is an engineering status, **not** a retroactive declaration of 14 weeks of team work.

- Repository: https://github.com/gliiitchyyyy/munipermit-csp39
- Development source: `phase2/mvp`; unmerged draft PR #1.
- Completed core implementation: Accounts (simulated staff), applications and documents, zoning/fees/receipt, completeness, independent departmental review, information request/pause/restart/lapse, day-25/30 scheduler, permit issuance/expiry/extension, public register, metrics and audit.
- Verified backend: 27 passing tests and 85.39% application-only statement coverage on `de556ee794caef07c66263a21d427dec0a580496` (CI run 51392515151).
- Verified Docker HTTP smoke on earlier source: run 51392302952, including complete permit issue/extension and protected public projection.
- 500 synthetic applications and 12 reviewers: seed command available and sample-size unit verification executed. Seed is not evidence of a municipal pilot.
- Extended restore/200-user load QA: workflow created; results to be recorded separately after execution.
- Report: original Part 1 plus working Phase 2 17-20 supplement. PDF working draft available through the ChatGPT conversation in which it was generated; repository currently holds textual plans.
- Outstanding: municipal SSO or sponsor-approved adapter, full security/accessibility/cross-browser audits, cloud deployment and uptime proof, TA clarification of policy assumptions, review by real group members, signoff and handover.

For honest project presentation, cite exact GitHub Actions runs instead of stating all release requirements have been met.
