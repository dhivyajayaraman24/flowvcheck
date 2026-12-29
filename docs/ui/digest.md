<!-- sha256:d4c25415475af3b5c575cb8682694286b0a88713547df9a8f140af0402ad97f6 -->

## Navigation
- menu: Membership records, Renewal payments, Class schedule, Class attendance, Attendance reports, Expiry reminders, Membership, Classes, Check-in, Check-in, Gym visits, Class rosters, My schedule

## Screen: Membership records (`members`)
- heading: Membership records
- action: View record
- table: Membership records: Member, Branch, Current plan, Expires on, Status, Action
- statuses: Active, Expired
- personas: Management

## Screen: Renewal payments (`payments`)
- heading: Renewal payments
- heading: No confirmed renewals yet
- personas: Management

## Screen: Class schedule (`schedule`)
- heading: Class schedule
- action: Publish class
- action: Edit class
- table: Class schedule: Class, Starts, Trainer, Branch, Action
- dialogs: publish-class, edit-class
- personas: Management

## Screen: Class attendance (`manage-rosters`)
- heading: Class attendance
- action: Open roster
- table: Class attendance: Class, Starts, Branch, Roster, Action
- statuses: Not finalized, Finalized
- personas: Management

## Screen: Attendance reports (`reports`)
- heading: Attendance reports
- heading: Present
- heading: No-show
- heading: Qualifying bookings
- statuses: Later release
- state: notice: Both rates use the same denominator. Consolidated rates use combined bookings, not an average of branch rates.
- personas: Management

## Screen: Expiry reminders (`reminders`)
- heading: Membership expiry reminders
- heading: Reminder schedule
- field: Days before expiry (text, required)
- action: Save branch override
- statuses: Later release
- personas: Management

## Screen: Member record (`member-detail`)
- heading: Alex Morgan
- heading: Current membership
- action: Back to records
- action: Edit membership
- statuses: Active
- dialogs: edit-membership
- personas: Management

## Screen: Membership (`membership`)
- heading: Your membership
- heading: Unlimited Monthly
- heading: Plan your next visit
- heading: Classes
- heading: QR check-in
- action: Renew membership
- action: Browse classes
- action: Show QR code
- statuses: Active
- personas: Member

## Screen: Classes (`classes`)
- heading: Classes
- heading: Strength Circuit
- heading: Studio Cycle
- heading: Mobility Flow
- heading: Strength Foundations
- heading: Full Body Conditioning
- action: Book a spot
- action: Book a spot
- action: Cancel booking
- statuses: 4 spots left, Full, Confirmed, Started
- dialogs: book-class, cancel-booking
- personas: Member

## Screen: Check-in (`member-check-in`)
- heading: QR check-in
- heading: Alex Morgan
- heading: Having trouble scanning?
- statuses: Active
- personas: Member

## Screen: Hosted checkout (`checkout`)
- heading: Hosted checkout
- heading: Renewal summary
- action: Back to membership
- personas: Member

## Screen: Payment result (`renewal-result`)
- heading: Payment successful
- heading: Payment details
- action: Back to membership
- action: View membership
- statuses: Payment successful
- personas: Member

## Screen: Check-in · Scan QR (`desk-check-in--scan`)
- heading: Gym check-in
- heading: Gym visits
- field: Scanned QR code (text, required)
- action: Verify and check in
- action: View gym visits
- personas: Front-Desk Staff

## Screen: Check-in · Manual lookup (`desk-check-in--manual`)
- heading: Gym check-in
- heading: Gym visits
- field: Member name or ID (text, required)
- action: Find member
- action: View gym visits
- personas: Front-Desk Staff

## Screen: Gym visits (`gym-visits`)
- heading: Gym visits
- table: Recorded gym visits: Member, Branch, Check-in time, Method
- personas: Front-Desk Staff

## Screen: Class rosters (`desk-rosters`)
- heading: Class rosters
- action: Open roster
- table: Class rosters: Class, Starts, Branch, Roster, Action
- statuses: Not finalized, Finalized
- personas: Front-Desk Staff

## Screen: My schedule (`trainer-schedule`)
- heading: My schedule
- action: Open roster
- table: My schedule: Class, Starts, Branch, Roster, Action
- statuses: Not finalized
- personas: Trainer

## Screen: Class roster (`roster-detail`)
- heading: Mobility Flow
- heading: Roster details
- action: Back to classes
- action: Mark present
- action: Finalize roster
- table: Booked members: Booked member, Attendance, Action
- statuses: Not finalized, Unmarked
- state: notice: Attendance can be corrected here after front-desk staff or the assigned trainer finalizes the roster.
- dialogs: correct-attendance, finalize-roster
- personas: Management, Front-Desk Staff, Trainer

## Dialog: Edit membership (`edit-membership`)
- screen: member-detail
- heading: Edit membership
- field: Current plan (text, required)
- field: Expiry date (date, required)
- action: Close dialog
- action: Cancel
- action: Save membership
- footer: Cancel, Save membership
- personas: Management

## Dialog: Publish class (`publish-class`)
- screen: schedule
- heading: Publish class
- field: Class name (text, required)
- field: Start time (UTC) (datetime-local, required)
- field: Assigned trainer (select, required): Maya Chen, Leo Rivera
- field: Branch (select, required): Riverside
- field: Available places (number, required)
- action: Close dialog
- action: Cancel
- action: Publish class
- footer: Cancel, Publish class
- personas: Management

## Dialog: Edit class (`edit-class`)
- screen: schedule
- heading: Edit class
- field: Start time (UTC) (datetime-local, required)
- field: Assigned trainer (select, required): Maya Chen, Leo Rivera
- action: Close dialog
- action: Cancel
- action: Save schedule
- footer: Cancel, Save schedule
- personas: Management

## Dialog: Correct attendance (`correct-attendance`)
- screen: roster-detail
- heading: Correct attendance
- field: Attendance status (select, required): Present, No-show
- action: Close dialog
- action: Cancel
- action: Save correction
- footer: Cancel, Save correction
- personas: Management

## Dialog: Book class (`book-class`)
- screen: classes
- heading: Book class
- action: Close dialog
- action: Cancel
- action: Confirm booking
- footer: Cancel, Confirm booking
- personas: Member

## Dialog: Cancel booking (`cancel-booking`)
- screen: classes
- heading: Cancel booking
- action: Close dialog
- action: Cancel
- action: Cancel booking
- footer: Cancel, Cancel booking
- personas: Member

## Dialog: Finalize roster (`finalize-roster`)
- screen: roster-detail
- heading: Finalize roster
- action: Close dialog
- action: Cancel
- action: Finalize roster
- footer: Cancel, Finalize roster
- personas: Front-Desk Staff, Trainer

## Formats
- date: "2026-01-04" -> Jan 4, 2026
- date: "2027-01-04" -> Jan 4, 2027
- dateTime: 1799055000000 -> Jan 4, 4:30 AM EST
- period: [2027, 1] -> Q1 2027

## Prototype only, never build
- persona-switcher: Switches between personas for review
- management-scope: Switches between the two documented management access scopes
- sample-data: Identifies demonstration records and environment
- checkout-preview: Simulates provider checkout outcomes without accepting or charging a card
- provider-update: Simulates a later confirmation for a pending provider payment
- qr-preview: Supplies representative scan values and simulates an outage without using a camera or a live service
- email-preview: Represents confirmation email delivery without sending mail
- reminder-preview: Previews send-time eligibility and future dates without sending reminders
