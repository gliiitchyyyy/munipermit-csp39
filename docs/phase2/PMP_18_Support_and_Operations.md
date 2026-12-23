# 18. Support and Operations Plan

**Status:** Proposed hand-over plan, pending TA and municipal IT approval.

## 18.1 Service ownership and support model

Proposed future owner: Municipal IT unit, with business policy owner Director of Building Permits. The academic development team transfers runbooks, source, configuration baseline, user guides, known issues, and access administration instructions. Proposed service hours are **07:00–20:00 on working days**. Availability objective is >=99.5% in that window, but no production observation exists yet.

## 18.2 Severity and incident response

| Severity | Example | Operational response |
|---|---|---|
| Critical | Permit issued over objection or data leak | Halt issuance; protect evidence; escalate to director and IT immediately |
| High | Applicants unable to submit / all reviewers blocked | Triage and workaround; record an incident |
| Medium | Reminder delays or incorrect counts with safe issuing gate | Investigate, correct in approved change |
| Low | Cosmetic text or help issue | Add to maintenance backlog |

Ticket fields: ID, timestamp, reporter, owner, severity, affected application, impact, remediation, retest, closeout. Do not store personal documents in tickets.

## 18.3 Monitoring, backups and restoration

Monitor backend uptime, queue/job execution, review day-25/day-30 notifications, 60-day lapses, permit expiry, storage, and failed authentications. The `python manage.py maintenance` management command currently performs scheduled business-rule processing and is called hourly by the dedicated Docker Compose scheduler service. Production needs an independently supervised scheduler with alerting and an uptime monitor.

Proposed daily PostgreSQL and drawing-file backups, retention and encryption controls, offsite copy, and tested end-to-end restore. A ten-year records-retention goal is a *policy requirement* and cannot be demonstrated during the term.

## 18.4 Training and guides

Applicant: create account, verify email, submit and track, provide receipt and reply. Clerk: receipt verification, completeness, recheck. Reviewer: own queue, conditional/rejection rules, information requests. Director: three-approval gate, issuance and metrics. Admin/IT: access reviews, audit, backups and restoration. Guides in Arabic and English are pending.

## 18.5 Hand-over checklist

- [ ] Sponsor-approved configuration and outstanding policy decisions
- [ ] Source, release tag, deployment scripts and credential transfer
- [ ] Named operational owner, backup owner and escalation contacts
- [ ] Runbooks, user guides and training evidence
- [ ] Production monitoring and an executed restore drill
- [ ] Formal acceptance and support transition record


## 18.6 Online operations readiness

Free Render web services may spin down when idle and their local disks are ephemeral, so availability and persistence targets cannot be asserted from successful local tests. The current GitHub deployment guide requires a durable private object store for engineering drawings, an approved email transport for applicant verification, and an externally managed business-rules scheduler. A public endpoint does not automatically constitute approved departmental operations or municipal SSO.
