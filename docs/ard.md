# Architecture Requirements Document (ARD)

## Document Metadata

- **Product/Application:** Gym Management Platform
- **Version:** 1.2
- **Product requirements baseline:** Approved Gym Management Platform PRD v1.2

---

## 1. Architecture Summary

Deliver three React surfaces—a Member Mobile App, a Front-Desk/Trainer App, and a Management Portal—backed by a modular Python Django application with Django REST Framework, a separately deployed Python worker from the same codebase, and managed PostgreSQL. The member and staff apps are installable web apps. PostgreSQL transactions protect renewal application, booking capacity, roster finalization, and handoff to the worker. Managed identity, hosted payment checkout, and transactional email keep authentication, card entry, and mail delivery outside the core application.

The pilot serves one live branch. A shared non-production environment validates multi-branch authorization with synthetic records and sandbox integrations. Live multi-branch operations, management reporting, leads, commissions, automatic renewal charging, and configurable expiry reminders are later releases. The pilot captures class attendance but does not publish class attendance metrics.

## 2. Architecture Drivers

- PRD-FR-001 and PRD-FR-002 — Preserve membership and expiry integrity through migration, administrative changes, and provider-confirmed renewals.
- PRD-FR-003 — Verify eligibility at the desk, support online manual lookup, and preserve a supervisor-approved outage path.
- PRD-FR-004, PRD-FR-005, and PRD-FR-013 — Keep booking capacity, trainer assignments, roster finalization, and scoped attendance corrections consistent.
- PRD-FR-006 and PRD-FR-012 — Send pilot confirmations reliably; support configurable expiry emails after the pilot without coupling delivery to renewal or booking success.
- PRD-FR-007, PRD-FR-008, and PRD-NFR-001 — Enforce branch, assignment, and ownership boundaries for records, protected writes, and later reporting totals.
- PRD-FR-009, PRD-FR-010, and PRD-FR-011 — Preserve module boundaries for later leads, commissions, automation, and expanded notifications without shipping them in the pilot.
- PRD-NFR-002 — Confirm the pilot jurisdiction and applicable privacy, payment, and messaging obligations before live approval; keep raw card data off the platform.
- CON-001 through CON-005 — One live pilot branch, multi-branch testing, no fixed cost or launch date, conditional reuse of the payment provider, and limited migration.

## 3. Architecture Principles

1. Keep each business invariant in the server-side transaction that owns the change; do not rely on client state for eligibility, capacity, or permissions.
2. Keep deployment simple for the pilot. Isolate external side effects from committed business changes and preserve branch scope in every module.
3. Reuse established repository and platform patterns where appropriate.
4. Keep presentation, orchestration, domain, integration, and persistence concerns separated.

## 4. System Context

### 4.1 Actors

- **Member** — Views their membership, initiates renewal, manages class bookings, and presents a QR code for gym check-in.
- **Front-desk staff** — Look up members, record eligible visits, and mark and finalize class attendance at assigned branches.
- **Trainer** — Views their schedule and marks and finalizes rosters for assigned classes.
- **Branch manager** — Administers records and corrects finalized class attendance within authorized branches; later configures branch reminder overrides and views scoped reports where authorized.
- **Central manager** — Operates across authorized branches; later manages the default reminder schedule and consolidated reports.
- **Pilot operations and support** — Reconcile imports, monitor service and integrations, and coordinate outage response and recovery.

### 4.2 External Systems

| ID | System | Purpose | Interface | Owner |
|---|---|---|---|---|
| EXT-001 | Managed identity service | Sign-in, verified identities, and workforce MFA | Managed identity protocol and token validation; protocol details TBD in ARC-OQ-002 | Identity vendor operates service; pilot technical lead administers integration (assumption) |
| EXT-002 | Payment provider | Hosted checkout and authoritative payment status | Hosted checkout redirect and authenticated status updates; provider contract TBD in ARC-OQ-003 | Payment provider operates service; gym finance owns merchant relationship (assumption) |
| EXT-003 | Managed transactional email | Send confirmations and later expiry reminders; surface delivery status | Send API and provider delivery status interface; exact contract TBD in ARC-OQ-002 | Vendor operates service; business owns account |
| EXT-004 | Existing gym tools | Export active records, current plans, and expiry dates; retain historical records | Controlled file export/import; format TBD in ARC-OQ-005 | Gym operations owns source access and reconciliation (assumption) |
| EXT-005 | Managed cloud platform | Host workloads and data; provide recovery and telemetry | Managed hosting, database, dashboards, and alerts | Cloud vendor operates managed services; pilot technical lead owns application operation (assumption) |

## 5. Technology Stack

| Layer | Technology | Version/Constraint | Rationale |
|---|---|---|---|
| Frontend | React | Use the repository-supported React stack; installable member and staff web apps and a browser Management Portal | Standard frontend technology stack for generated applications. |
| Backend | Python, Django, Django REST Framework | Versions TBD in ARC-OQ-001; modular Django API and a separately deployed Python worker from the same codebase | Django REST Framework provides request validation and supports generated OpenAPI documentation. |
| Data | Managed PostgreSQL | Managed major version TBD in ARC-OQ-001; transactional system of record and outbox | Supports atomic writes and database constraints for renewal, capacity, and roster integrity. |
| Hosting | Managed cloud services | No provider preference; provider and approved region TBD in ARC-OQ-001; isolated live production | Limits small-team operational overhead and keeps live data out of the shared test environment. |

## 6. Logical Architecture

### 6.1 Components

#### COMP-001 — Member Mobile App

- **Responsibility:** Installable React app for membership, checkout, bookings, and QR presentation.
- **Inputs:** Member session, membership and class data, payment outcome, QR credential.
- **Outputs:** Renewal, booking, cancellation, and QR issuance requests.
- **Dependencies:** COMP-004, EXT-001, EXT-002.
- **Repository Area:** `TBD` (ARC-OQ-001).

#### COMP-002 — Front-Desk/Trainer App

- **Responsibility:** Installable React app for QR camera scanning, online manual check-in, trainer schedules, and attendance marking and finalization.
- **Inputs:** Workforce session, scanned code or lookup query, scoped schedules and rosters.
- **Outputs:** Check-in, attendance mark, and finalization requests; explicit saved or failed results.
- **Dependencies:** COMP-004, EXT-001, camera access on approved pilot devices.
- **Repository Area:** `TBD` (ARC-OQ-001).

#### COMP-003 — Management Portal

- **Responsibility:** Manage memberships, plans, classes and trainer assignments; correct finalized attendance; later expose scoped reports and configuration.
- **Inputs:** Manager session, scoped records, authorized edits, later report filters and settings.
- **Outputs:** Administrative writes, correction requests, and later reporting and configuration requests.
- **Dependencies:** COMP-004, EXT-001.
- **Repository Area:** `TBD` (ARC-OQ-001).

#### COMP-004 — Modular Django Application

- **Responsibility:** Enforce authorization; own memberships, payments, visits, classes, bookings, rosters, audit, and integration contracts. Keep later features behind domain-module boundaries.
- **Inputs:** Authenticated app requests, payment status updates, delivery status updates, approved imports.
- **Outputs:** Scoped API results, committed domain records, durable jobs and audit events.
- **Dependencies:** COMP-006, EXT-001, EXT-002, EXT-003.
- **Repository Area:** `TBD` (ARC-OQ-001).

#### COMP-005 — Background Worker and Scheduler

- **Responsibility:** Process outbox confirmations and integration jobs, track delivery outcomes, and apply approved retention rules; later schedule expiry reminders and other approved workflows.
- **Inputs:** Committed outbox jobs, retry state, approved retention rules, later reminder schedules.
- **Outputs:** Provider requests, job and delivery outcomes, policy-controlled cleanup, and operational signals.
- **Dependencies:** COMP-006, EXT-003; EXT-002 where needed for reconciliation under ARC-OQ-003.
- **Repository Area:** `TBD` (ARC-OQ-001).

#### COMP-006 — Managed PostgreSQL

- **Responsibility:** Store platform records, role and branch scope, audit data, and durable jobs; enforce transactional invariants and support point-in-time recovery.
- **Inputs:** Authorized database operations from the API and worker.
- **Outputs:** Committed state, scoped query results, and recovery data.
- **Dependencies:** EXT-005.
- **Repository Area:** `TBD` for schema and migrations (ARC-OQ-001).

### 6.2 Data Flow

1. **Identity and activation:** The managed service authenticates the user. One-time invitations link imported records to verified member identities; missing, shared, or conflicting addresses go to staff verification. Django resolves application ownership, roles, and assignments on protected requests.
2. **Renewal:** Django creates a pending renewal and returns hosted checkout details. A browser return is not proof of payment. On authenticated provider confirmation, Django matches the provider reference to the intended renewal and applies the expiry change once in the same transaction as the audit record and email outbox job. Pending, failed, and canceled payments do not extend membership.
3. **Gym check-in:** Django issues a short-lived, single-use QR credential without personal details (assumption). Staff scan it; the API checks staff branch scope and current eligibility, then atomically consumes the credential and writes the visit. Online manual lookup uses the same eligibility rules. During an outage, staff use the supervisor-approved procedure; the app does not show an unsaved visit as recorded.
4. **Class booking and attendance:** The API books against transactional capacity, releases spots for eligible cancellations before start, and enqueues confirmation on booking commit. Assigned trainers or branch-scoped front-desk staff mark attendance and finalize rosters. Finalization preserves present marks and changes only unmarked, non-canceled bookings to no-shows. Scoped managers alone can correct finalized statuses. Gym visits and class attendance remain separate.
5. **Asynchronous delivery:** The worker claims committed jobs, sends through the email provider, tracks delivery status, and retries according to job state. Delivery failures never reverse a completed renewal or booking. Provider-level duplicate handling is resolved in ARC-OQ-007.
6. **Later reporting and reminders:** Reports derive counts and rates from non-canceled bookings in finalized rosters, within management scope. Consolidated rates use combined denominators. The reminder scheduler uses the branch override or central default, applies edits to future dates only, and rechecks expiry, confirmed renewal, and email eligibility before sending. A reminder does not renew or charge a membership.

## 7. Architecture Decisions

### ARD-DEC-001 — React Web Delivery on Managed Cloud

- **Status:** Accepted
- **Related Requirements:** PRD-FR-003, PRD-FR-005, PRD-NFR-002

**Decision**

Use React for all surfaces, with installable member and staff web apps and a browser portal. Host in a managed region approved for the pilot; use local development, shared non-production, and isolated production.

**Rationale**

This avoids app-store release dependencies and operating gym-hosted infrastructure during the pilot.

**Consequences**

- Installation, camera permissions, QR scanning, and accessibility must be verified on the supported device set. Installability does not imply offline roster sync or offline check-in.

**Alternatives Considered**

- App-store distribution with a native shell and gym-operated hosting were considered; neither was selected for the pilot.

### ARD-DEC-002 — Modular Django API, PostgreSQL, and Transactional Outbox

- **Status:** Accepted
- **Related Requirements:** PRD-FR-001, PRD-FR-002, PRD-FR-004, PRD-FR-006, PRD-FR-013

**Decision**

Use a modular Python Django API with Django REST Framework and a separately deployed Python worker from the same codebase. Persist domain changes and corresponding jobs in one PostgreSQL transaction. Retry and deduplicate jobs using durable state and stable keys.

**Rationale**

Django REST Framework provides request validation and supports generated OpenAPI documentation. One transaction protects business changes and task handoff without needing a separate broker. Separating the worker keeps slow integrations outside interactive requests.

**Consequences**

- PostgreSQL carries both domain and job workloads. Monitor backlog age and contention; database deduplication alone cannot guarantee exactly-once external email delivery.

**Alternatives Considered**

- Django Ninja and plain Django views were considered as API layers; Django REST Framework was selected. Keeping the worker on Node.js was considered; moving it to Python keeps both deployments in the same codebase.
- Per-domain services, in-process jobs, an outbox relay to a managed queue, and post-commit queue publication with reconciliation add complexity or leave a gap the direct outbox avoids.

### ARD-DEC-003 — Managed Identity and Scoped Access

- **Status:** Accepted
- **Related Requirements:** PRD-FR-007, PRD-FR-013, PRD-NFR-001

**Decision**

Use one managed identity service, require MFA for staff, trainers, and managers, link imported members by verified one-time invitation, and enforce application scopes in the Django API.

**Rationale**

Managed authentication and application-owned authorization separate identity verification from branch and roster assignments.

**Consequences**

- Ambiguous email addresses require staff verification. A verified identity alone does not grant access to a member record or branch.

**Alternatives Considered**

- Separate workforce identity, in-app authentication, and automatic email-based member linking were considered but not selected.

### ARD-DEC-004 — Hosted Payments and Managed Email

- **Status:** Accepted
- **Related Requirements:** PRD-FR-002, PRD-FR-006, PRD-FR-012, PRD-NFR-002

**Decision**

Use the current payment provider only if it supports hosted checkout and payment status updates. Use a business-owned managed transactional email account with delivery status. Pilot email is limited to payment and booking confirmations apart from account activation; expiry reminders are a later email release.

**Rationale**

Hosted checkout keeps card entry outside the platform, and delivery status lets support distinguish completed business actions from notification failures.

**Consequences**

- Verify provider capabilities before live approval. If the current payment provider is unsuitable, select a replacement before enabling live payments.

**Alternatives Considered**

- Immediate payment provider replacement and delivery through an existing mail relay were not selected as defaults.

### ARD-DEC-005 — Single-Use QR and Operational Fallback

- **Status:** Accepted
- **Related Requirements:** PRD-FR-003, PRD-NFR-001

**Decision**

Use server-generated, short-lived codes that can be accepted only once. Retain online manual lookup and a supervisor-approved outage procedure without offline synchronization.

**Rationale**

One-time acceptance limits replay, and a live eligibility check prevents a code from substituting for current access rights.

**Consequences**

- QR issuance and scan validation depend on connectivity. Staff need an approved and rehearsed fallback.

**Alternatives Considered**

- Reusable short-lived codes and stable member codes allow repeated presentation of the same credential and were not selected.

### ARD-DEC-006 — Audit, Retention, Recovery, and Support

- **Status:** Accepted
- **Related Requirements:** PRD-FR-001, PRD-FR-002, PRD-FR-007, PRD-FR-013, PRD-NFR-001, PRD-NFR-002

**Decision**

Audit agreed material actions, apply scheduled retention by record type once rules are approved while honoring holds, use managed point-in-time recovery, and operate with managed dashboards, alerts, a named support contact, and an escalation runbook.

**Rationale**

These controls make data changes traceable and give a small team clear recovery and escalation procedures.

**Consequences**

- Retention periods and recovery targets require approval. Restore, hold, and alert routing must be exercised before launch as applicable.

**Alternatives Considered**

- Snapshot-only recovery, manually approving each cleanup batch, and daily manual monitoring were not selected.

### ARD-DEC-007 — Extend the Pilot Modules for Later Releases

- **Status:** Proposed
- **Related Requirements:** PRD-FR-008, PRD-FR-009, PRD-FR-010, PRD-FR-011, PRD-FR-012

**Decision**

Start later features in the existing module boundaries (assumption): scoped reports over authoritative booking and roster data, separate lead and commission records, and worker-scheduled reminders and automation. Defer a dedicated reporting read model until measured reporting load or freshness targets justify it.

**Rationale**

This reuses pilot data and controls without requiring a separate reporting pipeline before launch.

**Consequences**

- Validate later query load and freshness. Reminder scheduling must not introduce catch-up sends for elapsed dates or trigger a charge.

**Alternatives Considered**

- A dedicated reporting pipeline from the pilot onward was not selected because volume and freshness needs are not yet settled.

## 8. API and Integration Architecture

First-party routes and envelopes below are proposed (assumption; ARC-OQ-001). Validate requests using Django REST Framework serializers and publish OpenAPI contracts generated from the API definitions. Version first-party REST under `/v1`; isolate provider-specific schemas in adapters and version stored job payloads independently.

### ARD-API-001 — Membership and Renewal

- **Type:** REST
- **Operation/Topic:** `GET /v1/me/membership`; `POST /v1/me/renewals`; `GET /v1/me/renewals/{id}`; scoped membership administration under `/v1/memberships`.
- **Provider:** COMP-004.
- **Consumers:** COMP-001, COMP-003.
- **Authentication:** Managed identity token and server-side ownership or management scope.
- **Versioning:** `/v1`.

**Request/Input Contract**

Authenticated member context, renewal selection where applicable, or an authorized membership edit. Use a request idempotency key for checkout creation (assumption).

**Response/Output Contract**

Membership and expiry, renewal ID and status, hosted checkout URL when needed, and provider reference for authorized management views.

**Error Handling**

Reject unauthorized access and invalid edits; a repeated renewal-start request with the same valid key returns the original result. A redirect never applies an extension.

### ARD-API-002 — Payment Provider Integration

- **Type:** REST
- **Operation/Topic:** Provider hosted checkout creation; `POST /v1/integrations/payments/events` for provider status updates (assumption; ARC-OQ-003).
- **Provider:** EXT-002 for checkout; COMP-004 for status ingestion.
- **Consumers:** COMP-004, COMP-001, EXT-002.
- **Authentication:** Provider credentials for checkout creation and provider-authenticated status updates; exact verification method TBD in ARC-OQ-003.
- **Versioning:** Provider API version and first-party adapter `/v1`.

**Request/Input Contract**

Checkout uses the expected renewal reference, amount, and applicable currency. Updates identify the provider payment, status, and matching transaction details without raw card data.

**Response/Output Contract**

Hosted checkout reference; authenticated update acknowledgment; platform renewal and payment status tracked separately from the email job.

**Error Handling**

Reject unverifiable events. Do not apply unmatched or inconsistent updates; route to reconciliation. Deduplicate provider updates and protect the renewal effect so equivalent confirmations cannot extend the same renewal twice. Non-success statuses do not extend membership.

### ARD-API-003 — Gym Check-In

- **Type:** REST
- **Operation/Topic:** `POST /v1/me/check-in-code`; scoped member lookup; `POST /v1/branches/{id}/visits`.
- **Provider:** COMP-004.
- **Consumers:** COMP-001, COMP-002.
- **Authentication:** Managed identity token; member ownership for issuance and assigned-branch scope for check-in.
- **Versioning:** `/v1`.

**Request/Input Contract**

For a visit, submit the scanned credential or a scoped member selection for manual check-in, with the destination branch.

**Response/Output Contract**

Short-lived QR credential for the member; saved visit reference or a reason appropriate for authorized desk staff.

**Error Handling**

Deny invalid, expired, consumed, or ineligible scans without creating an accepted visit. A transport failure is not a saved visit; apply the approved fallback if service is unavailable.

### ARD-API-004 — Classes, Booking, and Rosters

- **Type:** REST
- **Operation/Topic:** `/v1/classes` for schedule, bookings, rosters, marking, and finalization; scoped manager correction under the finalized roster resource.
- **Provider:** COMP-004.
- **Consumers:** COMP-001, COMP-002, COMP-003.
- **Authentication:** Managed identity token; server-side booking ownership, trainer assignment, branch scope, or manager permission as applicable.
- **Versioning:** `/v1`.

**Request/Input Contract**

Class, booking, trainer, and roster references; booking intent or cancellation; attendance mark, finalization intent, or authorized correction.

**Response/Output Contract**

Schedule and availability, booking status, scoped roster state, and persisted attendance result.

**Error Handling**

Reject out-of-scope access, capacity conflicts, invalid cancellation or roster transitions, and unauthorized corrections. Serialize attendance writes against finalization so a stale edit cannot silently change a finalized result (assumption; ARC-OQ-008).

### ARD-API-005 — Durable Jobs and Email Delivery

- **Type:** Queue
- **Operation/Topic:** PostgreSQL `outbox` for confirmation, integration, and later scheduled notification jobs.
- **Provider:** COMP-004 and later scheduler; COMP-005 dispatches through EXT-003.
- **Consumers:** COMP-005.
- **Authentication:** Restricted workload/database credentials; provider API credentials and authenticated delivery updates where applicable.
- **Versioning:** Versioned job types and payloads; vendor-specific schemas isolated from domain records.

**Request/Input Contract**

Stable job key, type, payload version, record reference, and execution eligibility. For later reminders, key the send to its membership expiry and lead time (assumption).

**Response/Output Contract**

Job processing and provider delivery status linked to the originating records. Job and delivery states do not change payment or booking status.

**Error Handling**

Retry recoverable failures, deduplicate by stable key, surface terminal failures, and reconcile ambiguous provider sends under ARC-OQ-007. For reminders, revalidate the schedule and eligibility at dispatch.

### ARD-API-006 — Pilot Data Import

- **Type:** File
- **Operation/Topic:** Controlled active-member import batch; format TBD in ARC-OQ-005.
- **Provider:** EXT-004 exports; COMP-004 validates and imports.
- **Consumers:** Authorized migration operator and COMP-004.
- **Authentication:** Restricted access to source export, transfer, and import execution.
- **Versioning:** Documented file mapping for each rehearsed batch (assumption).

**Request/Input Contract**

Active member records, current plans, expiry dates, and source identifiers needed for reconciliation; exclude historical payments and attendance.

**Response/Output Contract**

Batch reconciliation results, accepted and rejected records, and actionable discrepancies without exposing unnecessary member data.

**Error Handling**

Reject or quarantine malformed and ambiguous input; reruns must not create duplicate member records. Resolve discrepancies before live approval.

### ARD-API-007 — Later Management Operations

- **Type:** REST
- **Operation/Topic:** `/v1/management` resources for reports, leads, commissions, reminder defaults and overrides, and approved automation settings; detailed paths TBD in ARC-OQ-009 and ARC-OQ-010.
- **Provider:** COMP-004.
- **Consumers:** COMP-003; trainer commission visibility only if allowed by the approved policy.
- **Authentication:** Managed identity token and server-enforced operation and branch permissions.
- **Versioning:** `/v1`; later feature contracts defined per release.

**Request/Input Contract**

Scoped report filters, approved lead and commission operations, and versioned schedule or workflow settings (assumption).

**Response/Output Contract**

Scoped results or updated settings. Attendance reports return present and no-show counts and rates over finalized, non-canceled bookings; zero-denominator handling TBD in ARC-OQ-009.

**Error Handling**

Deny access beyond scope, reject invalid settings or transitions, and preserve current settings if validation fails.

## 9. Data Architecture

Classifications below are proposed (assumption). Approved durations and hold rules are TBD in ARC-OQ-004. The scheduled retention process applies deletion or anonymization only under approved rules and honors holds. Records needed for statutory retention, audit, or recovery follow the approved policy, including handling of restored copies.

### DATA-001 — Identity Links, Roles, Branches, and Assignments

- **Purpose:** Map managed identities to application users and scope.
- **System of Record:** EXT-001 for identity and MFA; PostgreSQL for application links, roles, and assignments.
- **Classification:** Confidential.
- **Retention:** Account and access policy TBD (ARC-OQ-004).
- **Key Relationships:** Identity to application user; workforce user to branch or trainer assignment; member identity to member record.

### DATA-002 — Member, Plan, and Membership

- **Purpose:** Hold member records, current plans, expiry, and renewal eligibility inputs.
- **System of Record:** PostgreSQL after pilot cutover.
- **Classification:** Confidential.
- **Retention:** Member and membership policy TBD (ARC-OQ-004).
- **Key Relationships:** Member to membership and plan; membership to renewals, visits, and bookings through the member.

### DATA-003 — Renewal and Payment Reference

- **Purpose:** Track renewal status, financial references, and the applied expiry effect; no raw card data.
- **System of Record:** EXT-002 for provider payment state; PostgreSQL for renewal state and recorded provider references.
- **Classification:** Restricted.
- **Retention:** Approved financial and dispute-related policy TBD (ARC-OQ-004).
- **Key Relationships:** Renewal to membership and provider payment; applied renewal to confirmation job.

### DATA-004 — Visit and QR Credential State

- **Purpose:** Record accepted gym visits and enforce single-use QR acceptance.
- **System of Record:** PostgreSQL.
- **Classification:** Confidential.
- **Retention:** Visit retention TBD (ARC-OQ-004); QR lifetime and credential-state cleanup TBD (ARC-OQ-008).
- **Key Relationships:** Visit to member, branch, and staff actor; credential state to member and accepted visit when used.

### DATA-005 — Class, Booking, and Class Attendance

- **Purpose:** Maintain schedules, capacity, booking status, roster finalization, and corrected attendance.
- **System of Record:** PostgreSQL.
- **Classification:** Confidential.
- **Retention:** Class, booking, and attendance policy TBD (ARC-OQ-004).
- **Key Relationships:** Class to branch and trainer assignment; booking to member and class; attendance to booking and finalized roster.

### DATA-006 — Audit Events, Outbox Jobs, and Delivery State

- **Purpose:** Trace agreed material changes and recover asynchronous handoffs and notification outcomes.
- **System of Record:** PostgreSQL for application records; EXT-003 supplies provider delivery outcomes.
- **Classification:** Restricted.
- **Retention:** Separate audit, job, and delivery retention policies TBD (ARC-OQ-004); preserve deduplication and reconciliation as required.
- **Key Relationships:** Audit event to actor or integration source, record, and branch where applicable; job and delivery state to triggering business record.

### DATA-007 — Later Feature Records

- **Purpose:** Store leads, commission entries and adjustments, automation settings, and reminder schedules.
- **System of Record:** PostgreSQL (assumption under ARD-DEC-007).
- **Classification:** Confidential for leads and settings; Restricted for commission records.
- **Retention:** Later feature policies TBD (ARC-OQ-004 and ARC-OQ-010).
- **Key Relationships:** Leads and settings to authorized branch scope; commissions to trainer and qualifying activity; reminder override to branch and central fallback default.

### Data Migration

- **Required:** Yes.
- **Approach:** Rehearse a controlled import of active member records, current plans, and expiry dates. Reconcile source identifiers, counts, plans, and expiry values, resolve discrepancies, and issue verified invitations only after linkage checks. Leave inactive and historical payment and attendance records in the existing tools. Confirm pilot branch, cutover ownership, and input mapping in ARC-OQ-005.

## 10. Security Architecture

### ARD-SEC-001 — Identity, Branch Scope, and Roster Authorization

- **Related Requirements:** PRD-FR-007, PRD-FR-013, PRD-NFR-001

The implementation must:

- Validate managed identities; require staff, trainer, and manager MFA; link imported members through verified one-time invitations with manual verification for exceptions.
- Enforce member ownership, trainer assignment, front-desk branch assignment, and management scope on protected reads and writes. Restrict finalized corrections to authorized managers and apply branch scope to report totals and reminder settings.

The implementation must not:

- Trust client-supplied scope or use UI visibility as authorization. Grant a record link when the address is missing, shared, or conflicting without staff verification.

### ARD-SEC-002 — Pilot Compliance and Provider Boundaries

- **Related Requirements:** PRD-FR-002, PRD-FR-006, PRD-FR-012, PRD-NFR-002

The implementation must:

- Identify the pilot jurisdiction and document applicable privacy, retention, payment, and messaging obligations with verification evidence and business sign-off before live launch. Confirm reminder eligibility obligations before that later release.
- Use hosted card entry, verify provider payment updates, and apply approved record policies while honoring holds.

The implementation must not:

- Store or log raw card details, treat checkout return as payment confirmation, or proceed with live operation while an applicable obligation remains unresolved.

### ARD-SEC-003 — QR Replay Resistance and Material-Action Audit

- **Related Requirements:** PRD-FR-001, PRD-FR-002, PRD-FR-003, PRD-FR-007, PRD-FR-013, PRD-NFR-001

The implementation must:

- Enforce short-lived single-use QR acceptance and current eligibility; apply the same eligibility rules to manual check-in.
- Record who or what acted, what changed, and when for role and branch assignment changes, membership edits, renewal status changes, roster finalizations, and manager corrections. Restrict audit access and preserve records under approved retention and holds.

The implementation must not:

- Record a second accepted visit from a consumed credential, infer class attendance from a gym visit, or expose audit data outside authorized scope.

### Security Controls

- **Authentication:** One managed identity service; workforce MFA; verified one-time member invitations with staff verification of exceptions.
- **Authorization:** Server-side permission and scope checks for every protected operation using application-owned assignments.
- **Secrets Management:** Managed secret storage and restricted workload access, with separate environment credentials and rotation procedures (assumption; ARC-OQ-002).
- **Encryption:** TLS in transit and managed encryption at rest for production data and backups (assumption; configuration and key ownership in ARC-OQ-002).
- **Audit Logging:** Durable material-action audit records with scoped access, actor or integration source, timestamp, and change details; avoid copying unrelated sensitive data into audit events.
- **Dependency/CVE Scanning:** Enforced by BuildIQ's build checks.
- **SBOM:** Not in scope for now.

## 11. Reliability, Performance, and Scalability

### ARD-OPS-001 — Peak Check-In Performance

- **Target:** End-to-end p95 scan-to-result latency at measured peak branch arrival load. Both the load profile and latency threshold are TBD in ARC-OQ-006 and must be agreed before go-live.
- **Validation Method:** Measure peak arrivals, then run a representative scan-to-result test on actual staff devices and branch connectivity. Report p95 and failed or unsaved attempts separately.

### ARD-OPS-002 — Managed Database Recovery

- **Target:** Meet agreed recovery time and maximum data-loss targets after a point-in-time restore; numerical RTO and RPO TBD in ARC-OQ-006.
- **Validation Method:** Restore to an isolated environment before launch, time service recovery, compare recovered data to known markers, and verify payment and job reconciliation before any external sends resume.

### ARD-OPS-003 — Transactional Integrity and Job Recovery

- **Target:** No duplicate expiry extension when a confirmed payment is replayed; only one confirmed booking in a last-spot race; at most one accepted visit per QR; no lost job for a committed test transaction after worker interruption; no no-show classification before authorized finalization.
- **Validation Method:** Exercise sandbox payment replays, concurrent booking and QR attempts, worker interruption and restart, and roster state transitions. Verify persisted state and outbox recovery directly.

### ARD-OPS-004 — Later Reporting Freshness

- **Target:** Qualifying finalizations and manager corrections appear within the approved reporting freshness threshold, TBD in ARC-OQ-009.
- **Validation Method:** Time from committed finalization or correction to visibility for branch and consolidated reports, reconcile counts and denominators, and validate query load before adding a dedicated reporting read model.

## 12. Observability

- **Logging:** Structured API, worker, and integration records with correlation IDs, outcomes, and appropriate scoped references. Store the application audit trail separately from diagnostic logs.
- **Metrics:** Check-in p95 and failures, payment update lag and reconciliation exceptions, oldest pending job age, worker retry and terminal-failure counts, email delivery outcomes, and database health.
- **Tracing:** Correlate API requests, provider events, and worker attempts across asynchronous handoffs without including sensitive payloads.
- **Alerting:** Managed dashboards and alerts for check-in outages, delayed payment updates, and email backlog. Route to a named pilot support contact with an escalation runbook; thresholds and coverage TBD in ARC-OQ-006.
- **Sensitive Data Restrictions:** Exclude raw card data, secrets, QR credentials, invitation tokens, and unnecessary member information from telemetry. Restrict access and apply the approved retention policy.

## 13. Deployment Architecture

- **Environments:** Local development; one shared non-production environment with synthetic multi-branch data and sandbox integrations; isolated production for the single live pilot branch.
- **Deployment Model:** Managed cloud serves three React surfaces, a modular Python Django API using Django REST Framework, a separately deployed Python worker from the same codebase, and managed PostgreSQL with point-in-time recovery. Provider and region are TBD in ARC-OQ-001.
- **Configuration Management:** Separate environment configuration, secrets, provider accounts or sandbox credentials, and databases. Store runtime branch settings and approved policies in scoped application configuration (assumption); prohibit non-production workloads from using live provider credentials or pilot member data.
- **Rollback:** Not in scope for now.
- **Infrastructure as Code:** Not in scope for now.

## 14. Testing Architecture

Required test levels:

- Unit tests — Cover renewal-state rules, expiry evaluation, booking and roster transitions, and later report calculations and reminder eligibility.
- Integration tests — Use PostgreSQL to verify transactional capacity, QR consumption, roster finalization, audit persistence, outbox recovery, retention holds, and import reconciliation.
- Contract tests — Verify provider payment and email status handling and first-party API contracts using sandbox integrations or representative fixtures.
- End-to-end tests — Exercise renewal, confirmations, QR and manual check-in, booking and cancellation, roster marking and finalization, and manager correction across the three surfaces. Rehearse outage fallback and recovery before launch.
- Security tests — Use synthetic multi-branch data to verify allowed and denied reads and writes, MFA, account-linking exceptions, and QR expiry and replay handling.
- Performance tests, where applicable — Run peak device-based scan-to-result tests and later report freshness checks against ARD-OPS-001 and ARD-OPS-004.

Minimum quality expectations:

- **Coverage Threshold:** Enforced by BuildIQ's build checks.
- **Blocking Security Severity:** Enforced by BuildIQ's build checks.
- **Required Build/Lint Checks:** Enforced by BuildIQ's build checks.

## 15. Architecture Constraints

- ARC-CON-001 — The implementation must follow the mandated technology stack in Section 5: React for the frontend and Python with Django for the backend, using Django REST Framework for the API and a separately deployed Python worker from the same codebase.
- ARC-CON-002 — Operate one live pilot branch across all three surfaces; validate multi-branch workflows with synthetic data in non-production. No live cross-branch member access during the pilot.
- ARC-CON-003 — No fixed budget or go-live date is established; use pilot evidence to validate expansion scope and cost.
- ARC-CON-004 — Reuse the current provider only if it supports hosted checkout and payment status updates. No raw card storage and no automatic renewal charging in the pilot.
- ARC-CON-005 — Confirm the pilot jurisdiction and satisfy applicable privacy, retention, payment, and messaging obligations before live approval. Deploy in an approved managed region.
- ARC-CON-006 — Import active member records, current plans, and expiry dates only; preserve historical records in the legacy tools.
- ARC-CON-007 — Pilot confirmation channel is email. Class attendance metrics, expiry reminders, expanded notifications, commissions, leads, and later automation are not pilot deliverables. No waitlist or offline roster sync in the pilot.

## 16. Risks and Trade-offs

| ID | Risk/Trade-off | Impact | Mitigation |
|---|---|---|---|
| ARC-RISK-001 | Delayed, duplicated, or mismatched payment updates | Incorrect expiry or manual intervention | Authenticate and match updates, apply renewal once, and rehearse provider reconciliation. |
| ARC-RISK-002 | A provider accepts an email but the worker stops before recording it | A retry may duplicate a message | Use stable send keys where supported, track provider outcomes, and define ambiguous-send reconciliation. |
| ARC-RISK-003 | Installable web app camera behavior varies by device or browser | Slow or failed desk scans | Validate installation, camera access, and scan latency on actual devices; keep online manual and approved outage paths. |
| ARC-RISK-004 | Missing or conflicting import identifiers and emails | Incorrect membership data or account links | Rehearse reconciliation, route exceptions to staff, and require verified one-time activation. |
| ARC-RISK-005 | Branch leakage in record queries or later totals | Privacy exposure | Apply server-side scope to each query and verify both permitted and denied access in test. |
| ARC-RISK-006 | Shared PostgreSQL serves interactive writes and job processing | Contention or delayed emails under load | Monitor latency and job age; revisit worker tuning or queue separation based on measured load. |
| ARC-RISK-007 | Retention cleanup or restore mishandles holds, deleted data, or sent jobs | Permanent data loss or repeated side effects | Verify hold behavior, restore into isolation, and reconcile before resuming external sends. |
| ARC-RISK-008 | Roster finalization races with marking or cancellation | Incorrect no-show or later report totals | Use transactional state transitions and test concurrent updates against the agreed roster rules. |

## 17. Open Architecture Questions

Owners are proposed by role (assumption). Calendar dates are TBD; decision points below identify when each item is needed.

| ID | Question | Owner | Status | Decision/Due Date |
|---|---|---|---|---|
| ARC-OQ-001 | Which cloud and approved region, managed PostgreSQL version, Python, Django, and Django REST Framework versions, repository areas, and concrete API route conventions will be used? | Technical lead and business owner | Open | Before provisioning and interface implementation |
| ARC-OQ-002 | Which managed identity and email services and exact protocols will be used? Confirm account administration, invitation expiry and verification flow, secret rotation, and encryption key ownership. | Technical lead and business owner | Open | Before identity and email integration |
| ARC-OQ-003 | Does the current payment provider qualify? Confirm provider status authentication and mapping, renewal effective-date rules, refund and dispute handling, and reconciliation ownership. | Finance and integration leads | Open | Before live payment approval |
| ARC-OQ-004 | Confirm jurisdiction, privacy/payment/messaging and retention rules, record classifications and periods, legal holds, and treatment of backups and restored records. | Business owner and compliance lead | Open | Before live launch approval; revisit for later releases |
| ARC-OQ-005 | Confirm pilot branch, source schema, import format, data reconciliation and cutover owners, and in-scope device and accessibility criteria. | Pilot operations and delivery leads | Open | Before migration rehearsal and pilot readiness review |
| ARC-OQ-006 | Set measured peak load and p95 latency threshold, RTO and RPO, alert thresholds, named support and coverage, and escalation and outage runbook ownership. Confirm pilot handling-time baselines and targets with operations. | Operations and technical leads | Open | Before pilot go-live; thresholds before their validation runs |
| ARC-OQ-007 | Confirm worker retry and terminal-failure handling, provider send idempotency or ambiguous-send reconciliation, and missing email and delivery failure handling. | Integration and support leads | Open | Before confirmation acceptance testing; revisit for reminders |
| ARC-OQ-008 | Confirm detailed permissions, check-in eligibility and QR lifetime, outage recording/reconciliation, booking and schedule change rules, and finalization timing, canceled sessions, concurrent writes, and correction history. | Pilot operations and technical leads | Open | Before affected pilot acceptance tests |
| ARC-OQ-009 | Confirm later cross-branch access, report windows and scope, zero-denominator display, freshness thresholds, and whether measured load requires a read model. | Management and technical lead | Open | Before live expansion and reporting implementation |
| ARC-OQ-010 | Confirm later lead stages, commission rules, automation and renewal consent, additional notification channels, reminder lead times and time zones, multi-branch schedule selection, eligibility, and comparable renewal baseline and target. | Management, finance, and delivery leads | Open | Before implementation or launch of the affected later release |

## 18. Feature Mapping

| Feature | Relevant Components | Decision IDs | Interface IDs | Security IDs |
|---|---|---|---|---|
| FEAT-001 | COMP-001, COMP-003, COMP-004, COMP-005, COMP-006 | ARD-DEC-002, ARD-DEC-003, ARD-DEC-004, ARD-DEC-006 | ARD-API-001, ARD-API-002, ARD-API-005, ARD-API-006 | ARD-SEC-001, ARD-SEC-002, ARD-SEC-003 |
| FEAT-002 | COMP-001, COMP-002, COMP-004, COMP-006 | ARD-DEC-001, ARD-DEC-003, ARD-DEC-005 | ARD-API-003 | ARD-SEC-001, ARD-SEC-003 |
| FEAT-003 | COMP-001, COMP-002, COMP-003, COMP-004, COMP-005, COMP-006 | ARD-DEC-002, ARD-DEC-003, ARD-DEC-006 | ARD-API-004, ARD-API-005 | ARD-SEC-001, ARD-SEC-003 |
| FEAT-004 | COMP-003, COMP-004, COMP-005, COMP-006 | ARD-DEC-002, ARD-DEC-004, ARD-DEC-007 | ARD-API-005, ARD-API-007 | ARD-SEC-001, ARD-SEC-002 |
| FEAT-005 | COMP-002, COMP-003, COMP-004, COMP-006 | ARD-DEC-001, ARD-DEC-003, ARD-DEC-007 | ARD-API-003, ARD-API-004, ARD-API-007 | ARD-SEC-001, ARD-SEC-002 |
| FEAT-006 | COMP-003, COMP-004, COMP-006 | ARD-DEC-003, ARD-DEC-007 | ARD-API-007 | ARD-SEC-001, ARD-SEC-002 |