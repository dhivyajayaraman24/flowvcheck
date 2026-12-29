# Product Requirements Document (PRD)

## Document Metadata

- **Product/Application:** Gym Management Platform
- **Version:** 1.2

---

## 1. Executive Summary

A small gym business needs one platform to replace the separate tools staff use to manage memberships, payments, and attendance. The platform has three surfaces: a Member Mobile App, a Front-Desk/Trainer App, and a Management Portal.

The first release pilots core workflows, including class attendance marking, at one live branch and validates cross-branch workflows in a test environment. The pilot will measure whether the platform saves staff time and inform rollout scope and cost. Later releases add live multi-branch operations, real-time reporting including class attendance metrics, lead management, trainer commissions, and further automation, including configurable membership expiry reminders starting with email.

## 2. Problem Statement

Staff lose time managing memberships, payments, and attendance across separate tools. The business has not yet measured the handling time for these tasks. Before launch, the pilot team will time a representative sample of each task type to establish where the platform needs to improve daily operations.

## 3. Product Vision

Members can renew and pay online, book classes, and check in from their phones. Front-desk staff can verify access and handle exceptions without switching tools, while trainers can see their schedules. Trainers and front-desk staff can record attendance for booked classes. Managers can oversee branches centrally, view current business performance including class attendance, manage leads and commissions, and automate routine work.

## 4. Goals and Success Measures

### 4.1 Goals

- Reduce staff handling time for membership, payment, and check-in tasks.
- Give members self-service renewal, payment, booking, and QR check-in, with email confirmations for transactions and bookings.
- Validate branch-scoped access and centralized oversight before enabling live multi-branch operations.
- Use the pilot to validate scope and cost before committing to a wider rollout.
- Improve the share of memberships renewed before expiry by sending eligible members scheduled email reminders after the pilot.

### 4.2 Success Measures

| ID | Measure | Baseline | Target | Measurement Method |
|---|---|---:|---:|---|
| KPI-001 | Median staff handling time for membership tasks | TBD (OQ-001) | TBD (OQ-001) | Time a representative pre-launch sample; repeat for comparable tasks during the pilot using the same timing rules. |
| KPI-002 | Median staff handling time for payment tasks | TBD (OQ-001) | TBD (OQ-001) | Time a representative pre-launch sample; repeat for comparable tasks during the pilot using the same timing rules. |
| KPI-003 | Median staff handling time for check-in tasks | TBD (OQ-001) | TBD (OQ-001) | Time a representative pre-launch sample; repeat for comparable tasks during the pilot using the same timing rules. |
| KPI-004 | Share of memberships renewed before expiry | TBD (OQ-011) | TBD; set before reminder launch (OQ-011) | Compare comparable cohorts before and after reminder launch. For each cohort, divide the number of memberships with a confirmed renewal before their originally scheduled expiry by the number due to expire in the measurement window. Use the originally scheduled expiry so an early renewal does not remove a membership from its cohort. |

## 5. Scope

### 5.1 In Scope

- **Pilot — Member Mobile App:** View membership status and expiry, initiate and pay for renewals online, view classes, book available spots, cancel before class starts, and present a QR code for check-in.
- **Pilot — Front-Desk/Trainer App:** Look up members and attendance at assigned branches, scan QR codes, check in eligible members manually when online, and let trainers view their own schedules. Trainers mark attendance and finalize rosters for their assigned classes; front-desk staff do so for classes at their assigned branches. Use a supervisor-approved fallback during outages.
- **Pilot — Management Portal and shared services:** Manage membership records and plans, maintain class and trainer schedules, allow authorized managers to correct finalized class attendance, send payment and booking confirmations by email, migrate active member records, and validate role-scoped multi-branch workflows in a test environment.
- **Later releases:** Live centralized multi-branch management, real-time reporting including class attendance counts and rates, lead management, trainer commissions, automated business operations including automatic renewal charging, and customer notifications beyond pilot email confirmations, including configurable membership expiry reminders starting with email.

### 5.2 Out of Scope

- Live operation at multiple branches and live cross-branch member access during the pilot.
- Automatic renewal charging, class waitlists, push notifications, and SMS during the pilot.
- Advanced reporting, lead management, and commissions during the pilot.
- Importing inactive members or historical payments and attendance for the pilot. Keep historical records in the existing tools.
- Building offline roster synchronization for the pilot. Outage handling uses a supervisor-approved process instead.
- Membership expiry reminders during the pilot; push and SMS are not part of the initial expiry reminder release.
- Class attendance metrics in management reports during the pilot.

## 6. Personas and Users

### PERSONA-001 — Member

- **Description:** A gym customer using the Member Mobile App.
- **Primary Need:** Renew, pay, book or cancel classes, and check in without staff assistance.
- **Key Pain Point:** Staff-dependent handling can add steps to routine visits and renewals (assumption; validate during the pilot).

### PERSONA-002 — Front-Desk Staff

- **Description:** Staff who assist members and record visits at assigned branches.
- **Primary Need:** Quickly verify membership eligibility, complete check-ins, handle exceptions, and mark attendance for booked classes at assigned branches.
- **Key Pain Point:** Membership, payment, and attendance work is split across tools.

### PERSONA-003 — Trainer

- **Description:** A trainer using the staff app to view their own schedule and mark attendance for their assigned classes.
- **Primary Need:** See assigned sessions and record attendance for booked classes they lead; in later releases, use commission information as permitted by the approved policy.
- **Key Pain Point:** Schedule visibility is a pilot need; the current scheduling pain is not yet confirmed.

### PERSONA-004 — Management

- **Description:** Branch managers and authorized all-branch managers using the Management Portal.
- **Primary Need:** Manage operations within their assigned scope, correct finalized class attendance where authorized, and, where authorized, oversee all branches. In the later reporting release, view class attendance metrics within their reporting scope.
- **Key Pain Point:** Core operational work is fragmented; centralized oversight and reporting are not yet in place as part of this platform.

## 7. Assumptions and Dependencies

### Assumptions

- ASM-001 — Management owns pilot membership and schedule administration; exact create and edit permissions are subject to OQ-004 (assumption).
- ASM-002 — Pilot class and trainer schedule administration occurs in the Management Portal; sources and edit permissions are subject to OQ-006 (assumption).
- ASM-003 — Later-release priorities identify capabilities required for the complete product, not a committed release order or schedule (assumption).

### Dependencies

- DEP-001 — Verify that the current payment provider supports hosted checkout and payment status updates. If it does not, resolve provider selection before approving live payments.
- DEP-002 — Obtain active member records, current plans, and expiry dates from the existing tools; retain access to historical records there.
- DEP-003 — Establish an email delivery service for transaction and booking confirmations.
- DEP-004 — Identify the pilot jurisdiction and verify applicable privacy, payment, and messaging obligations before launch approval.
- DEP-005 — Collect baseline timings, agree targets before go-live, and obtain supervisor approval for the outage procedure.

## 8. Functional Requirements

Must priorities apply to the stated release. A later-release Must is not a pilot launch blocker.

### PRD-FR-001 — Membership Administration

- **Priority:** Must (pilot)
- **Feature:** FEAT-001
- **Persona:** PERSONA-004, PERSONA-001

**Requirement**

The system shall let authorized management maintain member records, current plans, and expiry dates, and shall let members view their own current membership.

**Business Rationale**

A shared membership record replaces separate lookups for renewal and check-in.

**Acceptance Criteria**

1. When an authorized manager saves a plan or expiry change for a member, the member’s app displays the updated membership.
2. After pilot migration, reconcile active members, current plans, and expiry dates against the source; document and resolve discrepancies before go-live approval. Historical payments and attendance are not imported.

---

### PRD-FR-002 — Member-Initiated Renewal and Payment

- **Priority:** Must (pilot)
- **Feature:** FEAT-001
- **Persona:** PERSONA-001, PERSONA-004

**Requirement**

The system shall let a member initiate each renewal through hosted online checkout and apply the renewal only after confirmation from the payment provider. The pilot shall not initiate automatic charges.

**Acceptance Criteria**

1. For a confirmed successful payment, the member sees the payment result and the expiry calculated under the approved renewal rules; authorized management can match the renewal to its provider reference.
2. A pending, failed, or canceled payment does not extend the membership. If a pending payment is later confirmed, the system applies the renewal once.
3. Reprocessing the same successful provider update does not create a duplicate renewal. Reaching the expiry date without member action does not start a charge.

### PRD-FR-003 — QR and Exception Check-In

- **Priority:** Must (pilot)
- **Feature:** FEAT-002
- **Persona:** PERSONA-001, PERSONA-002

**Requirement**

The system shall let members present a QR code, let front-desk staff scan it, and record attendance only for eligible members. When online, staff shall be able to look up and check in an eligible member manually if scanning fails. During outages, staff shall use the supervisor-approved fallback.

**Acceptance Criteria**

1. Scanning the QR code of an eligible member at an authorized branch records a visit visible to authorized staff. An invalid code or ineligible membership produces a clear rejection and no accepted visit.
2. When a QR code cannot be scanned but the service is online, staff can find and manually check in an eligible member at their assigned branch; manual lookup does not bypass eligibility.
3. In an outage drill, staff follow the approved fallback without relying on the unavailable service. The app does not present an unrecorded visit as successfully saved.

### PRD-FR-004 — Class Booking and Cancellation

- **Priority:** Must (pilot)
- **Feature:** FEAT-003
- **Persona:** PERSONA-001

**Requirement**

The system shall let members view scheduled classes and availability, book available spots, and cancel before the class starts. Full classes shall be visible without a waitlist.

**Acceptance Criteria**

1. A member who books an available spot sees a confirmed booking and updated availability. If two members request the last spot, only one booking is confirmed.
2. A cancellation before class starts releases the spot and updates the member’s booking status. At or after the start time, self-service cancellation is unavailable.
3. A full class is visible as full, and the member cannot book or join a waitlist.

### PRD-FR-005 — Class and Trainer Schedules

- **Priority:** Must (pilot)
- **Feature:** FEAT-003
- **Persona:** PERSONA-003, PERSONA-004

**Requirement**

The system shall maintain the class schedule and trainer assignments and let trainers view their own schedules in the Front-Desk/Trainer App.

**Acceptance Criteria**

1. When an authorized user publishes a scheduled class and assigns a trainer, members see the class in the booking schedule and the assigned trainer sees it in their own schedule.
2. When an authorized user changes the scheduled time or trainer assignment, the updated details appear in the affected views. Trainers cannot use their schedule view to open another trainer’s schedule.

### PRD-FR-006 — Pilot Email Confirmations

- **Priority:** Must (pilot)
- **Feature:** FEAT-004
- **Persona:** PERSONA-001

**Requirement**

The system shall send member confirmations by email for successful online renewal payments and confirmed class bookings. Pilot confirmations shall not use push or SMS.

**Acceptance Criteria**

1. An end-to-end successful payment and an end-to-end confirmed booking each deliver a corresponding confirmation to the member’s test inbox.
2. A failed payment or unsuccessful booking does not send a success confirmation. An email delivery failure does not reverse or change a completed payment or booking.

### PRD-FR-007 — Branch-Scoped Access

- **Priority:** Must (pilot)
- **Feature:** FEAT-005
- **Persona:** PERSONA-002, PERSONA-003, PERSONA-004

**Requirement**

The system shall restrict front-desk access to member and attendance records for assigned branches, trainer access to their own schedules and class attendance rosters for their assigned classes, and management access to assigned branches or all branches according to role.

**Acceptance Criteria**

1. In a multi-branch test environment, a front-desk user can look up records at an assigned branch but cannot access another branch’s records; a trainer can see their assigned sessions but not another trainer’s schedule.
2. A branch-scoped manager can access only assigned branches. An authorized all-branch manager can access records for all configured test branches from the Management Portal.
3. In the multi-branch test environment, a trainer can open rosters only for their assigned classes, and front-desk staff can open rosters only for classes at their assigned branches. Managers cannot access rosters outside their management scope.

### PRD-FR-008 — Live Multi-Branch Operations and Reporting

- **Priority:** Must (later release)
- **Feature:** FEAT-005
- **Persona:** PERSONA-004

**Requirement**

The system shall let authorized management oversee live branches centrally and see real-time reports at branch and consolidated levels, subject to access scope and the reporting definitions and freshness agreed in OQ-008. Class attendance reports shall show present and no-show counts and rates. Both rates shall use non-canceled bookings in finalized class rosters as the denominator: the attendance rate is the present count divided by that denominator, and the no-show rate is the no-show count divided by the same denominator.

**Acceptance Criteria**

1. Authorized management can view branch-level and consolidated figures from the portal without merging exports; the figures reconcile against seeded data under the approved reporting definitions.
2. A qualifying event appears within the approved freshness threshold; a branch-scoped manager cannot see restricted data in reports or totals.
3. Given finalized and unfinalized rosters with present, no-show, and canceled bookings, the report counts only non-canceled bookings from finalized rosters. The present and no-show counts match those bookings’ recorded statuses, and each rate equals its count divided by the total qualifying bookings in the selected reporting scope. Consolidated rates use the combined qualifying bookings, not an average of branch rates.
4. When an authorized manager corrects a finalized booking from no-show to present, the report decreases the no-show count and increases the present count by one, recalculates both rates without changing the denominator, and reflects the correction within the approved freshness threshold.

### PRD-FR-009 — Lead Management

- **Priority:** Must (later release)
- **Feature:** FEAT-006
- **Persona:** PERSONA-004

**Requirement**

The system shall maintain lead records and track them through the lead process agreed in OQ-009.

**Acceptance Criteria**

1. An authorized user can record a lead and retrieve it with the agreed fields and current stage.
2. After an authorized user moves a lead through a permitted stage transition, the updated stage appears in the lead view.

### PRD-FR-010 — Trainer Commissions

- **Priority:** Must (later release)
- **Feature:** FEAT-006
- **Persona:** PERSONA-004, PERSONA-003

**Requirement**

The system shall track trainer commissions according to approved rules for qualifying activity, calculation, and adjustments.

**Acceptance Criteria**

1. Given approved test cases containing eligible and ineligible activity, resulting commission records match the expected amounts and identify the trainer and qualifying activity.
2. An approved adjustment produces the expected revised amount under the agreed rules, and only approved roles can view commission information.

### PRD-FR-011 — Business Automation and Expanded Notifications

- **Priority:** Must (later release)
- **Feature:** FEAT-004
- **Persona:** PERSONA-001, PERSONA-004

**Requirement**

The system shall automate approved operational workflows, including automatic renewal charging, and deliver customer notifications through approved channels. Triggers, consent, exceptions, and supported channels are subject to OQ-009.

**Acceptance Criteria**

1. Under the approved automatic-renewal policy, an eligible test membership triggers the configured charge when due; a membership that does not meet the policy does not trigger a charge.
2. For each approved workflow, the configured trigger produces the expected action and notification, if applicable; a failed action follows the approved exception path.

### PRD-FR-012 — Configurable Membership Expiry Reminders

- **Priority:** Must (later release)
- **Feature:** FEAT-004
- **Persona:** PERSONA-001, PERSONA-004

**Requirement**

After the pilot, the system shall send membership expiry reminders by email at configurable lead times measured in days before expiry. Authorized central management shall configure the default schedule in the Management Portal; authorized branch managers may override it for their assigned branches. At send time, the system shall send a reminder only if the membership is still approaching expiry, the upcoming expiry has no confirmed renewal, and the member is eligible to receive reminder emails. Schedule changes shall apply to future reminder dates for existing and new memberships without sending catch-up reminders for dates that have passed.

**Acceptance Criteria**

1. Given a central default and a different override for one branch, eligible members at that branch receive test emails at the override’s configured lead times, and eligible members at a branch without an override receive them at the default lead times.
2. An authorized branch manager can save an override for an assigned branch. Attempts to change the central default or another branch’s schedule with that branch-scoped account are denied and leave those settings unchanged.
3. If a member confirms a renewal or becomes ineligible for reminder emails after a reminder is scheduled but before it is sent, no reminder is sent for the previously scheduled expiry. No reminder is sent once that expiry has passed.
4. When a schedule changes while a membership is approaching expiry, the member’s remaining reminders follow the updated future dates rather than the superseded schedule. Newly created memberships use the updated schedule. An offset whose reminder date has already passed does not trigger a catch-up email.
5. An end-to-end test confirms delivery to the eligible member’s test inbox without sending a push notification or SMS and without initiating a renewal or charge.

### PRD-FR-013 — Class Attendance Marking and Finalization

- **Priority:** Must (pilot)
- **Feature:** FEAT-003
- **Persona:** PERSONA-002, PERSONA-003, PERSONA-004

**Requirement**

The Front-Desk/Trainer App shall let trainers mark booked members present and finalize rosters for their assigned classes, and let front-desk staff do the same for classes at their assigned branches. Non-canceled bookings that have not been marked present shall remain unmarked until an authorized user finalizes the roster, at which point the system shall classify them as no-shows. Only authorized managers may correct finalized attendance, within their management scope, through the Management Portal. Class attendance is recorded against a class booking, separately from gym check-in.

**Acceptance Criteria**

1. A trainer can save a present mark on a non-canceled booking for an assigned class, and front-desk staff can do so for a class at an assigned branch. Reopening the roster shows the saved mark. Neither role can mark or finalize an out-of-scope roster.
2. Given an unfinalized roster with a present booking, an unmarked non-canceled booking, and a canceled booking, the unmarked booking remains unmarked even if the class ends. When an authorized user finalizes the roster, the present booking stays present, the unmarked non-canceled booking becomes a no-show, and the canceled booking is not classified as present or as a no-show.
3. After finalization, an authorized manager can correct an attendance status within their management scope, and reopening the roster shows the corrected status. Attempts by trainers, front-desk staff, or out-of-scope managers to change the finalized result are denied and leave attendance unchanged.
4. Recording a gym QR check-in does not mark a class booking present, and marking a booking present does not create a gym visit.

## 9. Non-Functional Requirements

### PRD-NFR-001 — Enforce Access Across All Surfaces

- **Category:** Security
- **Priority:** Must

**Requirement**

The system shall enforce member, trainer, and branch-role access on the server for protected reads and writes, not only in the app interface.

**Acceptance Criteria**

1. In the multi-branch authorization test, direct requests using an out-of-scope member, trainer, or branch record are denied and return no protected data; unauthorized writes leave records unchanged.
2. The same test grants access to equivalent requests from correctly scoped accounts.

### PRD-NFR-002 — Live Pilot Compliance

- **Category:** Compliance
- **Priority:** Must

**Requirement**

The system shall meet the applicable privacy, payment, and messaging requirements identified for the pilot jurisdiction before live operation is approved.

**Acceptance Criteria**

1. The business records the pilot jurisdiction and applicable obligations, maps each applicable obligation to verification evidence, and signs off before live launch. An unresolved applicable obligation blocks approval.
2. End-to-end renewal testing verifies that card entry occurs on hosted checkout and raw card details are not stored by the gym platform.

## 10. User Journeys

### JOURNEY-001 — Renew a Membership Online

1. The member opens their membership and starts a renewal.
2. The member pays at hosted checkout; the platform waits for provider confirmation.
3. A successful payment extends the membership once and triggers an email confirmation. A payment that is not confirmed does not extend it.

**Related Requirements:** PRD-FR-001, PRD-FR-002, PRD-FR-006, PRD-NFR-002

### JOURNEY-002 — Check In at the Pilot Branch

1. The member presents their QR code; front-desk staff scan it.
2. The system checks eligibility and records an accepted visit. If scanning fails while online, staff can perform a manual lookup.
3. If the service is unavailable, staff follow the approved fallback.

**Related Requirements:** PRD-FR-003, PRD-FR-007, PRD-NFR-001

### JOURNEY-003 — Book a Class and View Its Schedule

1. An authorized user publishes a class with a trainer assignment; the trainer sees it in their schedule.
2. A member books an available spot and receives an email confirmation.
3. If the member cancels before class starts, the spot becomes available again.

**Related Requirements:** PRD-FR-004, PRD-FR-005, PRD-FR-006

### JOURNEY-004 — Verify Branch Access Before Expansion

1. A branch-scoped manager opens the Management Portal in the multi-branch test environment and views assigned branch records.
2. An authorized all-branch manager views records for all configured test branches from the same portal.
3. Tests verify that out-of-scope access is denied before live expansion is considered.

**Related Requirements:** PRD-FR-007, PRD-NFR-001

### JOURNEY-005 — Receive a Membership Expiry Reminder

1. Authorized central management sets the default reminder schedule. An authorized branch manager can set an override for an assigned branch.
2. At a scheduled lead time, the system checks that the membership still approaches expiry without a confirmed renewal and that the member is eligible for reminder emails. If so, the member receives an email reminder.
3. The member can use the existing renewal flow. Once the renewal is confirmed, the system does not send any remaining reminders for the previous expiry.

**Related Requirements:** PRD-FR-002, PRD-FR-012, PRD-NFR-001

### JOURNEY-006 — Record and Report Class Attendance

1. The assigned trainer or front-desk staff at the class’s branch opens the roster and marks attending booked members present.
2. An authorized user finalizes the roster. Unmarked, non-canceled bookings become no-shows. If a status is wrong after finalization, an authorized manager corrects it in the Management Portal.
3. In the later reporting release, management views present and no-show counts and rates for finalized rosters within its reporting scope.

**Related Requirements:** PRD-FR-004, PRD-FR-007, PRD-FR-008, PRD-FR-013, PRD-NFR-001

## 11. Feature Breakdown

### FEAT-001 — Memberships and Payments

- **Summary:** Membership records and member-initiated online renewals through hosted checkout.
- **Priority:** Must (pilot)
- **Related Requirements:** PRD-FR-001, PRD-FR-002, PRD-NFR-002

### FEAT-002 — Attendance and Check-In

- **Summary:** QR check-in, online manual check-in, and a supervisor-approved outage process.
- **Priority:** Must (pilot)
- **Related Requirements:** PRD-FR-003, PRD-FR-007, PRD-NFR-001

### FEAT-003 — Classes and Trainer Schedules

- **Summary:** Class availability, booking and cancellation, trainer schedule views, and attendance marking, roster finalization, and manager corrections for booked classes.
- **Priority:** Must (pilot)
- **Related Requirements:** PRD-FR-004, PRD-FR-005, PRD-FR-013

### FEAT-004 — Notifications and Automation

- **Summary:** Email confirmations in the pilot; configurable membership expiry reminders starting with email, additional channels, and approved workflows in later releases.
- **Priority:** Must (pilot confirmations; later expiry reminders and automation)
- **Related Requirements:** PRD-FR-006, PRD-FR-011, PRD-FR-012, PRD-NFR-002

### FEAT-005 — Branch Management and Reporting

- **Summary:** Test branch-scoped access during the pilot; add live centralized operations and real-time reporting, including class attendance counts and rates, later.
- **Priority:** Must (pilot access validation; later live operations and reporting)
- **Related Requirements:** PRD-FR-007, PRD-FR-008, PRD-NFR-001

### FEAT-006 — Leads and Trainer Commissions

- **Summary:** Track leads through an agreed process and calculate trainer commissions under approved business rules.
- **Priority:** Must (later release)
- **Related Requirements:** PRD-FR-009, PRD-FR-010

## 12. Constraints

- CON-001 — The pilot runs at one live branch across all three product surfaces. Cross-branch workflows are validated in a test environment.
- CON-002 — No fixed budget or go-live date is established. Use pilot findings to validate rollout scope and cost.
- CON-003 — Use the gym’s current payment provider only if it supports hosted checkout and payment status updates.
- CON-004 — Confirm the pilot jurisdiction and applicable privacy, payment, and messaging requirements before launch approval.
- CON-005 — Pilot migration is limited to active member records, current plans, and expiry dates; historical records remain in the existing tools.

## 13. Risks

| ID | Risk | Impact | Likelihood | Mitigation |
|---|---|---|---|---|
| RISK-001 | Payment updates arrive late, repeat, or do not match the expected renewal. | Incorrect expiry or desk intervention | Unassessed; validate at payment testing (OQ-002) | Test pending, delayed, failed, and repeated events; reconcile them with provider records. |
| RISK-002 | Migrated plans or expiry dates are incorrect. | Eligible members may be denied access or renewed incorrectly | Unassessed; validate at migration rehearsal (OQ-007) | Reconcile migrated records against source data and resolve discrepancies before go-live. |
| RISK-003 | Staff cannot verify eligibility during an outage. | Check-in disruption or missing attendance history | Unassessed; validate outage exposure and fallback (OQ-005) | Approve and rehearse the fallback, including how visits are reconciled. |
| RISK-004 | A role exposes another branch’s member or payment data. | Privacy exposure and loss of trust | Unassessed; validate in the multi-branch test (OQ-004) | Test server-side authorization with both allowed and denied access across branches. |
| RISK-005 | Timing samples are not comparable or targets are set after launch. | The pilot cannot show whether staff time improved | Unassessed; review baseline method (OQ-001) | Agree timing rules before collection and commit targets before go-live. |
| RISK-006 | Jurisdiction or compliance obligations are identified too late. | Launch approval is delayed | Unassessed; resolve jurisdiction and obligations (OQ-003) | Assign an owner and complete compliance review before launch approval. |

## 14. Open Questions

Owners below are proposed by role (assumption).

| ID | Question | Owner | Status | Decision/Due Date |
|---|---|---|---|---|
| OQ-001 | What task boundaries, sampling approach, and evaluation window will be used? What are the three measured baselines and agreed reduction targets? | Pilot operations lead | Open | Baselines and targets agreed before go-live |
| OQ-002 | Does the current provider support hosted checkout and payment updates? If not, which provider will be used? What renewal effective-date, refund, dispute, and reconciliation rules apply? | Finance and integration leads | Open | Before live payment approval |
| OQ-003 | What is the pilot jurisdiction, and which privacy, retention, payment, and messaging obligations apply? | Business owner | Open | Before launch approval |
| OQ-004 | What is the detailed permissions matrix, including membership edits and payment visibility? What rules determine check-in eligibility and QR validity? Who can book or check in across live branches later? | Operations lead | Open | Pilot rules before acceptance testing; cross-branch member rules before live expansion |
| OQ-005 | What does the supervisor-approved outage fallback allow, and how are visits recorded and reconciled afterward? | Pilot branch supervisor | Open | Before the outage drill and go-live |
| OQ-006 | Who owns schedule creation and edits? What rules govern booking eligibility, rescheduling, class cancellation, and any related member notices? | Pilot operations lead | Open | Before schedule and booking acceptance testing |
| OQ-007 | Which branch will pilot the platform? Who owns import reconciliation and cutover? What device, accessibility, and peak check-in performance criteria should the pilot verify? | Pilot operations and delivery leads | Open | Before pilot readiness review |
| OQ-008 | Which reports, definitions, branch filters, and freshness thresholds qualify as real-time reporting? | Management | Open | Before reporting implementation |
| OQ-009 | What lead stages, commission calculations and adjustments, automation triggers, automatic-renewal consent rules, and notification channels should later releases support? | Management and finance | Open | Before planning the affected releases |
| OQ-010 | Who owns pilot support and escalation, and who approves further rollout based on results and costs? | Business owner | Open | Before the pilot readiness review |
| OQ-011 | Which cohorts and measurement windows make the pre- and post-launch renewal rates comparable, and what baseline and improvement target will be used? | Management | Open | Before reminder launch |
| OQ-012 | What initial lead times, send times, and time zones apply? Which branch’s schedule applies when a membership is associated with multiple branches? Which preferences and messaging obligations determine email eligibility, and how should missing email addresses, failed deliveries, and duplicate send attempts be handled? | Management and delivery leads | Open | Before reminder acceptance testing |
| OQ-013 | When may a roster be finalized, and how should canceled class sessions, attendance edits made concurrently with finalization, and manager correction history be handled? | Pilot operations and delivery leads | Open | Before class attendance acceptance testing |
| OQ-014 | How should reports display attendance and no-show rates when there are no qualifying bookings, and which reporting windows should apply? | Management | Open | Before attendance reporting implementation |

## 15. Release and Rollout Considerations

- **Target Release:** Core pilot at one live branch; rollout date is not committed.
- **Rollout Approach:** Collect baselines and agree targets before go-live. Validate cross-branch access in a test environment. Launch the three surfaces at the pilot branch after functional, payment, security, and compliance checks pass. Review pilot results and costs before committing to wider rollout and sequencing later capabilities.
- **Migration Considerations:** Rehearse the import of active member records, current plans, and expiry dates; reconcile the imported records before launch. Keep historical records accessible in the existing tools.
- **Training/Support Considerations:** Walk front-desk staff through QR scanning, online manual lookup, and the outage procedure. Show trainers their schedule view and managers how branch permissions work. Train trainers and front-desk staff to mark attendance and finalize their in-scope rosters, and show authorized managers how to correct finalized attendance. Assign ownership for payment, access, and check-in support before launch.
- **Expiry Reminder Rollout:** Launch email reminders after the pilot. Before launch, establish the comparable renewal-rate baseline and agree the improvement target. Evaluate the post-launch rate using KPI-004.

## 16. Definition of Product Success

The product is successful when:

- During the pilot, median staff handling time meets the pre-launch target for each of the three task types: membership, payments, and check-in.
- Members complete core self-service workflows, staff can handle check-in exceptions, and cross-branch access behaves as intended in test.
- Management uses measured pilot outcomes and observed costs to decide whether and how to expand. The complete platform delivers the later-release capabilities against their approved business rules.
- All Must-priority requirements are accepted for the applicable release.
- Required quality, security, and compliance outcomes are evidenced.
- After expiry reminders launch, the share of memberships renewed before expiry meets the improvement target agreed before launch, measured against the comparable baseline.