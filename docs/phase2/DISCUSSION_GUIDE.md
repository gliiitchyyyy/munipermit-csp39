# MuniPermit CSP39 | Phase 2 Presentation and Discussion

**Scope:** Phase 2 implementation, execution evidence, deployment plan, PMP 17–20 and project closure. Phase 1 was already presented and discussed. Per the team's updated course announcement, the individual online test was cancelled; this guide contains **discussion and demonstration preparation only**.

## Presentation plan for five members (proposed, not invented contribution claims)

Each speaker explains roughly 1–2 minutes and hands off the demo. Allocate the speakers by confirmed group preference. These are **presentation responsibilities**, not assertions about who originally wrote each file.

| Speaker | Topic | What to demonstrate | Main idea to explain |
|---|---|---|---|
| 1 | Project outcome and scope | Intro slide; system architecture | React UI + Django REST API + PostgreSQL; two-week sprint mapping |
| 2 | Applicant submission and clerk workflow | File upload, computed fee, paid receipt reference, completeness decision | Zone A/B/C, 3 documents and no review before verified receipt |
| 3 | Parallel departmental reviews | Zoning/structural/fire roles; approvals and rejection | Three independent decisions, information request, 60-day reply and paused clock |
| 4 | Permit lifecycle and dashboard | Director issue gate, permit validity, extension, public register | PostgreSQL trigger plus service checks; one year validity, single 6-month extension |
| 5 | Quality, operations and limitations | GitHub CI, 37 tests, 85.58% coverage, 200-user load result | Failed p95 7,600 ms → fixed N+1 → p95 250 ms; backup/restore rehearsal and outstanding acceptance |

## Live demonstration (use fictional demo accounts only)

1. Run Docker and open http://localhost:3000. Log in as `demo_applicant`.
2. Submit a **Zone B / 3-floor / 200 m²** permit with three fictional PDF files. Expected fee: **100 JOD**. Record a test receipt reference.
3. Log in as `demo_clerk`; verify the receipt and pass completeness. Show that **three reviews** appear at once.
4. Log in as `demo_director`; try issuing before approvals. It must fail.
5. Use the zoning, structural and fire reviewer accounts to approve separately; demonstrate that a wrong-department review is blocked.
6. Log in as director and issue. Show generated number and one-year validity.
7. Show public register without applicant personal details. Return as applicant, request the one six-month extension and verify that a second extension fails.
8. Show tests and real GitHub Actions evidence. If the demo data is seeded (500 fictitious applications, 12 reviewers), identify it as **synthetic test data**, never as an actual municipal pilot.

**Development-only demo accounts:** `demo_applicant`, `demo_clerk`, `demo_zoning`, `demo_structural`, `demo_fire`, `demo_director` and `demo_admin`. Set a private `MUNIPERMIT_DEMO_PASSWORD` locally before creating them. Never publish or deploy these credentials.

## Discussion questions and concise answers

**Q. What distinguishes the MVP from the previous paper workflow?**  
A. Applications are submitted once; zoning, structural and fire review simultaneously rather than sequentially; the backend owns decisions and tracks active review days.  
عربي: بدل ما الملف يمر قسم وراء قسم، الثلاثة براجعوا بالتوازي، وكل قرار محفوظ.

**Q. Can the director override a rejection?**  
A. No. The service layer and PostgreSQL database trigger prevent issuing without all three approving decisions. Any rejection changes the case to Rejected.  
عربي: حتى لو حاولنا نصدر مباشرة من قاعدة البيانات، الـtrigger بمنع العملية.

**Q. How does the review clock work?**  
A. Active intervals are accumulated only while the application is in review. An information request pauses the clock and replying returns the case for clerk recheck. The implementation currently counts elapsed 24-hour days pending TA policy confirmation.  
عربي: العداد بوقف وقت طلب المعلومات وبرجع بعد إعادة فحص الموظف.

**Q. What happens if an applicant never answers?**  
A. The request lapses after 60 days; a scheduled job handles lapses, day-25 reminders, day-30 escalation and permit expiry.  
عربي: في أمر maintenance ينفذ كل ساعة داخل Docker.

**Q. How do fees and zoning work?**  
A. Fee = max(50, 0.5 × area m²) JOD. Zone A permits four floors, B three, C two. The server validates the limits.  
عربي: 200 متر = 100 دينار؛ 60 متر = 50 دينار بسبب الحد الأدنى.

**Q. Why Django, React and PostgreSQL?**  
A. A modular monolith is easier for a small team to implement, test and demonstrate. Django provides ORM, authentication and transactions; PostgreSQL provides the integrity trigger; React handles role-based screens.

**Q. Which tests did you really run?**  
A. The latest verified CI run passed 37 backend tests and measured 85.58% application-code coverage. A full-stack Docker HTTP smoke test passed. A synthetic 200-user read-only load test measured 250 ms p95 with 4,243 requests and zero failures after optimizing the public register.  
عربي: هاي نتائج GitHub Actions الفعلية، مش أرقام افتراضية.

**Q. What defect did you discover and fix?**  
A. The public permit register was issuing extra SQL queries for each row (N+1). The first load run failed at 7,600 ms p95. Adding `select_related("application")` and a constant-query regression test lowered p95 to 250 ms on the same synthetic workload.

**Q. Can this be deployed directly for real citizens?**  
A. No. The academic demo works, but real municipal SSO, production HTTPS hardening, a formal OWASP security assessment, complete WCAG/cross-browser checks, and a two-month pilot have not been completed.

**Q. What is Phase 2's PMP contribution?**  
A. Sections 17 implementation/deployment, 18 support/operations, 19 maintenance and 20 monitoring/control/closure. The implementation is supported by source commits and test evidence; handover and municipal acceptance remain planned.

**Q. How was automation used?**  
A. The project records tool-assisted drafting and code scaffolding in the academic-integrity disclosure, and validates claims through actual GitHub tests. Students review and explain the final product; personal contributions are recorded only when they occurred.

## Before presenting

- Each student should practice the whole flow and be able to answer any question, not only their assigned speaking portion.
- Do not state that a real two-month municipal pilot, sponsor meeting, full security review or public production deployment has happened.
- Keep a local Docker environment prepared; GitHub Actions URLs are fallback evidence.
- Save real screenshots of the demo (student-generated), include build/test status and actual contributor review when available.
- If the TA has revised the final report submission rules, follow the latest written announcement. The original brief specified **one full PMP 0–20 PDF**; Phase 2 alone adds PMP 17–20.
