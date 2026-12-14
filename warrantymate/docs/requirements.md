# Requirements and traceability

## Baseline and evidence

The baseline is the supplied *WarrantyMate — Project Part 2: Requirements Discovery and Specification* (November 2026). Its requirement identifiers are preserved here. P01 and P02 refer to participants described in that document, not to participants recruited for this repository.

P01 emphasized short entry, product-name search, and a seven-day in-app warning. P02 emphasized categories, early appliance warnings, and contact notes. Both asked for visible approaching deadlines and exportable records. The four required fields are a documented design compromise: name, category, purchase date, and warranty duration; brand remains optional. The compromise still requires participant evaluation.

Level 1 means working prototype functionality; Level 2 means a visible design demonstration whose complete workflow is not implemented; Level 3 means a future extension. Claims of implementation describe the included code, while actual check results belong in the validation record.

## Level 1 matrix

| P2 requirement | Included behavior | Main route / use cases | Acceptance evidence to inspect |
| --- | --- | --- | --- |
| FR-L1-01 Create Product | Four required fields; optional brand, channel, price, notes; invalid values block saving with field guidance. | `#add`; UC02 | Add a valid product; try a missing name, future date, and zero duration. |
| FR-L1-02 Automatic Expiration Calculation | Live estimated expiry from calendar-month duration; impossible dates and nonpositive durations are rejected. | `#add`, `#edit/<id>`; UC13 | Change purchase date and months; check January 31 and leap-year cases. |
| FR-L1-03 Warranty Classification | Text-labelled Active, Expiring Soon, Expired states use the current local calendar date and each reminder threshold. | Dashboard, lists, details; UC06, UC09 | Check expiry today, just inside/outside threshold, and yesterday. |
| FR-L1-04 Dashboard Prioritization | Status counts and a prominent approaching-deadline list; meaningful empty states and Add Product entry. | `#dashboard`; UC01 | Compare counts with the records; open an expiring product; inspect empty state. |
| FR-L1-05 Search by Product Name | Case-insensitive name matching with immediate results and a way to clear unmatched searches. | `#products`; UC04 | Search partial names and mixed case; use an unmatched keyword and clear it. |
| FR-L1-06 Filter and Sort | Search combines with category/status filters and nearest/latest expiry order. | `#products`; UC05 | Apply all controls together and reset them; confirm order. |
| FR-L1-07 Warranty Details | Dates, duration, days remaining, status, and any saved optional information. | `#product/<id>`; UC06 | Open records with and without optional values. |
| FR-L1-08 Edit Product | Pre-filled edit form; changes validate, persist, and update derived expiry/status with feedback. | `#edit/<id>`; UC07, UC13 | Edit a date and threshold, save, then reload. |
| FR-L1-09 Delete Product | Explicit confirmation with a cancel path before removal. | Details; UC08 | Cancel once and confirm once; verify counts and record existence. |
| FR-L1-10 In-App Expiration Reminder | Per-product reminder days, default seven; threshold changes classification immediately. | Details / edit; UC09, UC10 | Switch a product between seven and thirty days; test zero. |
| FR-L1-11 Local Persistence | Local records restore in the same origin/profile; failed writes give failure feedback. | Across routes; supports UC01–UC12 | Reload after saving; simulate blocked or exhausted storage. |
| FR-L1-12 Export and Restore | JSON backup and CSV export; complete JSON validation and replacement preview before confirmation. | `#backup`; UC11, UC12 | Export/reimport; cancel import; reject invalid input without mutation. |
| FR-L1-13 Optional Notes and Contact Data | Brand, channel, price, and notes remain optional behind additional details; contact details can be stored in notes. | Add/edit/details; UC02, UC07 | Save four-field record; save optional text; reopen it. |
| FR-L1-14 Feedback, Error Handling, Responsiveness | Visible feedback, labelled controls, focus indication, confirmation/error paths, and responsive desktop/mobile layouts. | Across routes | Browser task checks at desktop and smartphone sizes; keyboard walkthrough. |

The interface displays dates as estimates. The date convention is explained in [Data model](data-model.md); it is a product rule for this prototype, not a legal coverage calculation.

## Level 2 design demonstrations

| Requirement | Included demonstration | Deliberately incomplete scope |
| --- | --- | --- |
| FR-L2-01 Category-specific Registration Layouts | Digital-device and appliance-oriented form previews, including optional contact information. | No complete category-template workflow beyond the general working form. |
| FR-L2-02 Advanced Expiration Timeline | A clearly identified timeline demonstration using example records. | No full calendar navigation or synchronization service. |
| FR-L2-03 First-use Onboarding | Introductory guidance and contextual helper content. | No complete stateful, step-by-step onboarding tour. |

These previews are grouped in `#explore` so users can distinguish them from working record management.

## Level 3 future scope

| Requirement | Status | Prerequisites before implementation |
| --- | --- | --- |
| FR-L3-01 Email Notifications | Not implemented | An opted-in delivery service, backend scheduling, and delivery/error controls. |
| FR-L3-02 Order Screenshot Recognition | Not implemented | Image handling, OCR, source verification, and a confirmation step before saving extracted values. |
| FR-L3-03 Cross-device Synchronization | Not implemented | Accounts, authorization, conflict handling, remote storage, and revised privacy documentation. |

## Use case coverage

| Use case | User goal | Implementation entry |
| --- | --- | --- |
| UC01 | View Dashboard | Dashboard navigation. |
| UC02 | Add Product | Add Product action and validated form. |
| UC03 | Browse Products | My Products list. |
| UC04 | Search Products | Product-name search field. |
| UC05 | Filter and Sort Products | Category, status, and expiry order controls. |
| UC06 | View Warranty Details | Product link / detail view. |
| UC07 | Edit Product | Edit action from details. |
| UC08 | Delete Product | Delete request and confirmation dialog. |
| UC09 | View Expiring Alerts | Dashboard approaching-deadline list. |
| UC10 | Configure Reminder Period | Per-record reminder control. |
| UC11 | Export Product Records | JSON and CSV downloads. |
| UC12 | Import Product Records | File selection, validation, preview, replacement confirmation. |
| UC13 | Calculate Warranty Expiration | Included automatically by valid add/edit; no separate user action. |

## Design acceptance and study status

Software acceptance examines whether the stated interactions behave correctly. User evaluation examines whether people understand and can use them. The report's screenshots and software checks establish design and implementation evidence; they do not establish task-completion rates, satisfaction scores, or improved efficiency for real participants. A prospective protocol is provided in [Usability study](usability-study.md).
