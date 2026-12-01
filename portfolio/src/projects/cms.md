# Safe Passages Case Management System

## Summary

HIPAA-aligned case management platform that replaces underutilized legacy Zoho workflows with a normalized client hub, audit logging, and automated data entry for Safe Passages.

## Context

Safe Passages is a California nonprofit whose teams, including Community Engagement and Development (CED) and Behavioral Health and Social Work (BH & SW), track clients and services through a mix of a legacy Zoho Creator app, Excel workbooks linked to Microsoft Forms, and paper folders. The legacy app stored most records as subforms nested inside a single Face Sheet, and visitor sign-in required staff to manually look up names in a spreadsheet and copy them to the bottom of the sheet, cross-checking addresses by eye.

The active services on the current CMS are a clinical and non-clinical notes and client tracker for social workers in schools, and a client and service tracker for behavioral health workers involved with the Department of Domestic Violence. There are plans to introduce the CED team to the CMS via a newly built Visitor form that automatically prefills returning clients, as well as a document store to help organize clients involved with the Homelessness and Housing Incentive Program (HHIP). A further goal is to use this cross-team integrated system to compile data for Medi-Cal billing through a standardized collection of services provided by the BH & SW team.

## Design constraints

- **Compliance:** Every team and grant has its own data compliance requirements. HIPAA applies to client records, and FERPA is a consideration for school-related data. Every ePHI field needed tagging and, where the platform allows, encryption. Zoho cannot encrypt Name, Address, Radio, Dropdown, Multiselect, or Checkbox fields, so sensitive fields use encrypted single-line inputs where possible. A BAA with Zoho is confirmed.
- **Walk-in service model:** CED visitors are walk-ins, so case workers need to search the full client list rather than a caseload-only view. Access is controlled through team-based permissions, per-user report filtering, and the audit trail.
- **No client-facing IDs:** Clients are never given an ID number to manage, so staff identify them by name (first, last) and date of birth.
- **Maintainability after handoff:** The system is built by an AmeriCorps member whose term ends in June, and a dozen or so members on participating teams rotate out each year. That drove the choice of a low-code platform (Zoho), granular Permissions combined with Roles, and a documentation-first approach.
- **Incremental rollout:** Some teams are live while others are still onboarding, so the schema had to be modular, and every new grant or team had to plug into the same client hub backend without rework.
- **Non-blocking validation:** Duplicate-visit and address checks surface as alerts rather than hard stops, so front-desk workflow isn't interrupted.

## Ingestion and storage

**Client hub.** The Face Sheet is the single backend record for each client. All teams create or find clients through team-specific entry points (for example, a CED search page and a CED Face Sheet form) that upsert into the hub. Every other form references the client through a lookup on the Face Sheet record ID, a stable value with no PII, instead of the original name-plus-DOB formula key.

**Subform-to-form migration.** Clinical Notes, Case Notes, Grant Program, and Services and Activities were moved out of Face Sheet subforms into standalone forms. Each migration used a scheduled Deluge batch workflow that copied records in batches, skipped already-migrated rows via a Legacy_Row_ID field, and backfilled the new Client ID lookup.

**Search and matching.** Search pages (a Zoho Page with a stateless form and an HTML/Deluge snippet) check for an exact match on name and date of birth first. If none is found, they fall back to a fuzzy match that returns people matching 2 of 3 fields. This prompts staff to check spelling before creating a new record, and the selected Client ID prefills the next form.

**Grant data.** HHIP records live in a parent HHIP Client Documentation form with an award-letter subform (letter, signed copy, and receipt). Show/hide workflows collapse sections for the pre/post Herth Hope scales, required documents, and income and expense tracking. File uploads capture the paper documentation, and the only mandatory field is Client ID so records can be completed over several sessions.

**Security and audit.** Sensitive fields carry ePHI/PII/Encrypt flags. A custom audit log, split into five logs (create, update, delete, search, enrollment), captures user, timestamp, IP, form, and record ID. It flags all deletes, enrollment with no service, and cross-program enrollment.

## Future Considerations

**Client fragmentation.** One option is to fragment the Face Sheet into a team-specific client ID that links to a core user ID. This would make data privacy specific to each team, grant, or service while preserving a cross-team connection for Medi-Cal billing or any cross-team grant deliverables.
