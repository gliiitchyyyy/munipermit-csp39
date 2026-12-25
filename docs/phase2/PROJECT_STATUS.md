# MuniPermit Phase 2 source status — 24 December 2026

This file is the single current project-control entry point. It is an engineering status, **not** a retroactive declaration of 14 weeks of team work.

- Repository: https://github.com/gliiitchyyyy/munipermit-csp39
- Development source: `main`; Phase 2 MVP merged in commit `edbb2bc729a5671d3dad67e0c097dd17b248ef3d`.
- Completed core implementation: Accounts (simulated staff), applications and documents, zoning/fees/receipt, completeness, independent departmental review, information request/pause/restart/lapse, day-25/30 scheduler, permit issuance/expiry/extension, public register, metrics and audit.
- Verified latest CI: 37 backend tests passed, backend coverage was 85.58%, and the frontend build passed in run 51482094333.
- Verified Docker HTTP smoke on earlier source: run 51392302952, including complete permit issue/extension and protected public projection.
- 500 synthetic applications and 12 reviewers: seed command available and sample-size unit verification executed. Seed is not evidence of a municipal pilot.
- Extended QA: 500 fictional application seed, 501-case director analytics and protected-file/PostgreSQL restore passed. A first 200-VU load failed at p95=7,600 ms; an N+1 query fix reduced the retested read-only p95 to 250 ms over 4,243 requests with no errors (run 51393497570). See TEST_EVIDENCE.md and PERFORMANCE_FINDING.md.
- Report: original Part 1 plus Phase 2 PMP 17–20 supplement. The repository's Markdown plans are the maintained source for the current implementation evidence.
- Online demonstration is live: frontend `https://munipermit-csp39.vercel.app` and API `https://munipermit-csp39-api.onrender.com`. The public register and API were smoke-tested on 25 December 2026.
- Outstanding: municipal SSO or sponsor-approved adapter, full security/accessibility/cross-browser audits, long-term uptime and backup evidence, TA policy decisions, review by real group members, signoff and handover.

For honest project presentation, cite exact GitHub Actions runs instead of stating all release requirements have been met.
