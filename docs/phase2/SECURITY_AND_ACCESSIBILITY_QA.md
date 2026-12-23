# Release security and accessibility checklist - CSP39

**Assessment status:** Automated access-control cases passed in CI. A complete independent OWASP or WCAG audit has not been executed; no blanket security certification is claimed.

| Concern | Control / evidence | Status |
|---|---|---|
| Staff identity and roles | Backend role checks for Clerk, Reviewer, Director, Admin; fictional staff profiles | Partial: municipal SSO absent |
| A01 access control | Applicant owner filtering, reviewer department isolation, private file streaming and negative tests | Tested core paths; full endpoint matrix pending |
| Authentication and sessions | Password hash via Django, email link verification, token revoked at logout | Tested basic paths; throttling/production SSO pending |
| A03 injection | Django ORM and serializer input validation | Design reviewed; security scan pending |
| Upload attacks | Extensions allow-list (.pdf/.png/.jpg/.jpeg), 10 MB bound and protected storage | API tested; content scanning and malware inspection pending |
| Confidential files | API attachment access requires owner/authorized department; no static web file mount | Automated negative access tests |
| Public register | Limited issued-permit metadata; no identity or deed fields | Automated public projection tests |
| Broken business logic | Transactional 3-review completeness and 3-approval guard, with PostgreSQL constraint trigger | Positive/negative + direct DB-trigger tests |
| Logging / audit | Audit records created with actor/action/target and timestamps | Implemented; immutable external log storage pending |
| Backups | Docker-based restore drill workflow specified | Await actual successful workflow evidence |
| TLS and cookies | Development ports local-only; production reverse proxy/HTTPS configuration pending | Not accepted for public deployment |
| Vulnerable dependencies | GitHub Actions install/build, no comprehensive CVE scan | Pending |

## WCAG 2.1 AA and browser audit

- [ ] Keyboard-only traversal of all role-specific workflows.
- [ ] Contrast ratios for all buttons, badges and status chips.
- [ ] Label association for inputs, file uploads and error messages.
- [ ] Focus visible and reduced-motion preference (basic CSS implemented).
- [ ] Screen-reader inspection of dialogs, tables, form errors and heading sequence.
- [ ] Arabic/English RTL and layout review for every screen and action. Core toggle exists; incomplete strings remain.
- [ ] Chrome, Firefox, Safari and Edge latest-version testing.
- [ ] Usability test with at least five participants, submission time under ten minutes, with recorded consent and results.

**Gate:** Do not claim NFR-04 'zero high/critical' or NFR-06 AA conformance until a qualified review records evidence and retests any fixes.
