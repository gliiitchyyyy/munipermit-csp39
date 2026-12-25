# Phase 2 submission checklist (updated after online test cancellation)

This checklist applies to the group's **Phase 2 work only**. Phase 1 has already been discussed. The university course brief remains the source for technical requirements; the group reports that the separate individual online exam was cancelled. The revised official grading allocation has not been provided; do not reuse its old 16-mark online-test allocation.

## What to submit

**1. Final report PDF.** The printed October 2026 brief requests one full **PMP 0–20** PDF in the final submission. Preserve the already-completed Phase 1 PMP 0–16 unchanged and add Phase 2 evidence and completed PMP **17–20**. If the TA explicitly requests only a Phase 2 supplement, submit the Phase 2-only PDF instead of duplicating Phase 1.

**2. GitHub repository link:** https://github.com/gliiitchyyyy/munipermit-csp39 . Invite the real teaching assistant as a collaborator. Do not share credentials publicly.

**3. Working MVP demonstration:** run the Docker Compose project locally or use the live demonstration URL, and show the complete applicant → clerk → zoning/structural/fire → director path. The stable code is on `main` after the Phase 2 merge.

**4. Actual test evidence:** GitHub Actions run links, code coverage, one-click repeatable Docker smoke test, 200-user load result and backup/restore drill. See TEST_EVIDENCE.md. Capture application screenshots during a real demo; none should be fabricated.

**5. Presentation and discussion:** use the companion PowerPoint and DISCUSSION_GUIDE.md. Each speaker presents and can answer cross-section questions. No preparation for a cancelled online test is required.

**6. Academic integrity appendix:** tools used, their purpose, what was reviewed/changed and actual member contributions. The official brief explicitly requires generative-AI disclosure.

## Results established on 23 December 2026

- Backend: **37 passed**, **85.58%** application-code statement coverage (CI run 51482094333).
- Frontend TypeScript and Vite build: passed in the same run.
- Docker HTTP end-to-end application workflow: passed (run 51392302952).
- 500 synthetic pilot-scale case records and 12 reviewers: passed in test environment.
- Read-only 200 virtual users: baseline p95 **7,600 ms** failed, then p95 **250 ms** with 4,243 requests and 0 failures after fixing N+1 SQL queries (run 51393497570).
- PostgreSQL database + protected document restore drill: passed in CI (501 rows, 3 protected files).

## Do not claim completed

Municipal SSO or accepted substitute; actual hosted cloud/university permanent deployment; two-month real pilot; long-running 99.5% uptime; five-person formal usability study; full OWASP audit; complete WCAG AA and 4-browser testing; recorded TA policy sign-off. These remain pending and need real actions/approvals.

## Prepare the live demo

Install Docker Desktop, clone `main`, run `docker compose up --build -d` and `docker compose exec backend python manage.py seed_demo`, then open http://localhost:3000. Development-only test usernames are in README.md. The hosted demonstration is `https://munipermit-csp39.vercel.app`.

## Why there are two report forms

- **Phase 2 supplement:** suitable for checking work completed *after* Phase 1 (sections 17–20, implementation and verification).
- **Full final PMP:** the format specified in the printed brief (existing Phase 1 unchanged + supplement).

Confirm which PDF the TA accepts if newer instructions differ from the book.
