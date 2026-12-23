# MuniPermit CSP39 — Phase 2 Discussion & Demo Guide

**Purpose:** Help all five group members understand and defend the actual project. The original Part 1 document assigns section review and discussion ownership; it is not proof that any student individually wrote the AI-assisted source. Everyone must study the full workflow because the individual closed-book test uses the team's own figures.

## Five-person presentation allocation (proposed)

| Student | Part 1 review / speaking focus | Phase 2 explanation |
|---|---|---|
| Mohammad Hassan Twait (173981) | Charter, schedule, business case, project control | Explain 14-week plan, BAC 6,160 JOD, total 6,440 JOD, NPV +2,612.14 JOD, status evidence, and remaining approval |
| Mohammad Waleed Al Khob (173974) | Requirements, stakeholders and SRS/RTM | Explain Must versus Should, the applicant/clerk workflow, three required attachments, fee formula, receipt gate and stakeholder communications |
| Mahmood Shareef Kleb Shrideh (174025) | C4 / ERD / API / security | Explain three-tier modular monolith, PostgreSQL transaction + DB trigger, reviewer access control, protected documents and limitations of test-only municipal identity |
| Laith Ameer Aldoghme (174273) | Development approach, configuration and build | Explain hybrid lifecycle and three sprints, REST flow, independent reviews, pausable review clock, Docker deployment structure and CI |
| Saja Nasser Assaf Al Mahamid (163550) | Risk, quality, testing and acceptance | Explain risk register, positive/negative tests, simulated clock and expiry, privacy rules, actual GitHub Actions results and remaining NFR acceptance evidence |

**Academic-integrity reminder:** This is an allocation for study and speaking, not fabricated contributions. All material created with AI must be disclosed. Real commits, member reviews and code fixes must be attributed to the actual contributor.

## Suggested demo sequence (screen share)

1. Open the React portal. Log in as a fictional applicant. Submit residential details with zone B and exactly three floors; attach three fictional PDF documents. Verify that the fee is 100 JOD for 200 m² (FR-02, FR-12).
2. Record a receipt reference without processing an actual bank payment. Sign in as clerk, verify the receipt, then perform completeness (FR-03).
3. Confirm that three separate department review records exist simultaneously; each reviewer sees only their assigned department. Show zoning/structural/fire approvals independently (FR-04).
4. Demonstrate a negative path: try director issuance with one department pending or rejected; expect rejection. Then issue only after all three approvals (FR-07).
5. Explain 12 active days + 5 paused days + 13 active days = **25** active review days. Day 25 reminder, day 30 director alert, and no response within 60 days -> Lapsed (FR-05/06).
6. Show permit number, one-year expiry, one six-month extension, public register without personal fields and director dashboard. Confirm the second extension is refused (FR-08 to FR-11).
7. Show GitHub Actions jobs, automated test summary, actual coverage percentage, issue/decision register and the PMP 17–20 appendix.

## Questions with short English answers and Arabic explanation

**Q1. Why parallel review rather than sequential stamps?**
A: Zoning, structural and fire review independently within the same active review window. A single rejection ends the case, and three approvals are required to issue. 
شرح: الثلاث أقسام بيشتغلوا بنفس الوقت، مش واحد بعد الثاني.

**Q2. What does completeness require?**
A: A verified receipt, a site plan, structural drawings, ownership deed, valid floor limit and fee. The clerk creates exactly three reviews atomically.
شرح: أي نقص يمنع فتح المراجعات.

**Q3. How are fee and zoning rules calculated?**
A: Fee = max(50, 0.5 × area m²) JOD. Zone A allows 4 floors; B 3; C 2.
شرح: لو 80 م² الرسوم 50 دينار؛ ولو 200 م² الرسوم 100 دينار.

**Q4. What is an active review day?**
A: Time accumulated in In review status. Information-request periods are excluded. The policy of calendar vs municipal working day remains awaiting TA confirmation.
شرح: العداد بوقف أثناء طلب معلومات. ما ندّعي إن تفسير أيام العمل وافق عليه الدكتور.

**Q5. Why do we use database transactions and a trigger?**
A: Transactions prevent partially created reviews and partial permit issuance; the PostgreSQL trigger rejects direct permit inserts without all three approvals.
شرح: حتى لو حدا تجاوز الواجهة ما يقدر يصدر تصريح بدون الموافقات.

**Q6. When does an application lapse?**
A: After 60 days without answering an outstanding information request.
شرح: الطلب بتغير إلى Lapsed إذا ما وصل الرد ضمن الموعد.

**Q7. Permit validity and extension?**
A: One year from issue; a valid unstarted permit may be extended **once** by six months before expiry.
شرح: التمديد مرة وحدة فقط.

**Q8. What is the MVP?**
A: The smallest release that satisfies the agreed Must requirements end-to-end, not merely a front-end prototype.
شرح: مشروع شغال بمسار كامل وليس صفحات شكلية.

**Q9. What is the cost baseline (BAC)?**
A: 5 × 8 h/week × 14 weeks × 10 JOD/hour = 5,600 JOD labor. Add 560 contingency -> BAC 6,160. Management reserve 280 -> total 6,440 JOD.
شرح: احتياطي الإدارة مش داخل BAC.

**Q10. What is the NPV?**
A: Three-year classroom cash-flow assumption: initial 6,440 JOD, annual net benefit 3,640 JOD, discount rate 10%, NPV approximately **+2,612.14 JOD**.
شرح: قيمة موجبة مبنية على تقديرات تعليمية، مش بيانات بلدية حقيقية.

**Q11. Explain CPI, SPI and variance.**
A: CPI=EV/AC; SPI=EV/PV; CV=EV-AC; SV=EV-PV. For the Phase 1 hypothetical example PV=3,600, EV=3,300, AC=3,450: CPI≈0.957, SPI≈0.917, CV=-150, SV=-300 JOD. This is **not** actual Phase 2 performance.

**Q12. Which requirements can a five-person group defer?**
A: Per the instructor's note: FR-13 sequential permit numbers, FR-14 construction start, FR-15 GIS and FR-16 audit view may be reduced; the Must paths remain mandatory. Our scaffold includes some Should features. Significant scope changes should be confirmed with the sponsor.

**Q13. What are the main unresolved issues?**
A: Staff municipal SSO, confirmed active-day definition and conditional approvals, a production HTTPS deployment, security/load/accessibility/restore evidence, and written sponsor acceptance. Do not claim completion of missing evidence.

**Q14. Why should the public register not show applicant details?**
A: NFR-05 data minimization and sensitive ownership/engineering drawings protection; the public endpoint returns limited permit metadata only.

**Q15. Is the system already approved for a two-month pilot?**
A: No. This is an academic MVP implementation record. Pilot operation and citywide rollout are planned and require sponsor acceptance.

## Individual test preparation

- **Section A (4 marks):** Lifecycle, roles, MoSCoW, quality, configuration and testing questions.
- **Section B (6 marks):** NPV, BAC/reserves, CPI/SPI/CV/SV with the group's exact values.
- **Section C (6 marks):** Change request, permit business rule and a requirement-derived test design.

Each participant should independently reproduce the end-to-end demo and explain a rejected path before the discussion.
