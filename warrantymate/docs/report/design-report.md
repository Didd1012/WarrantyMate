# 0. Cover Page

**JINAN UNIVERSITY · 暨南大学**

**WarrantyMate: A User-Centered Web Application for Personal Warranty Management**

**Human-Computer Interaction — Project Part 3: Interaction and Interface Design**

| Field | Information |
|---|---|
| University | Jinan University |
| Academic unit | International School (国际学院) |
| Department / programme | Computer Science and Technology (programme stated in Part 2) |
| Author | Zhao Wendi (赵文帝) |
| Project type | Individual project |
| Instructor | Long Jinyi (龙锦益) |
| Date | December 14, 2026 |

# 1. Abstract

WarrantyMate is a user-centered web application for organizing personal warranty records and recognizing approaching expiration dates. Building on two interviews documented in Project Part 2, this report translates requirements into a coherent interaction design and a runnable browser prototype. The design combines an expiring-first dashboard, concise product entry, searchable records, understandable warranty details, adjustable in-app reminders, and explicit backup controls. Structural and behavioral diagrams explain how these interactions fit together. Interface snapshots and alternative designs document decisions concerning information hierarchy, progressive disclosure, feedback, and error prevention. The project emphasizes learnability, user control, accessibility, and privacy. Software verification and a planned usability study are distinguished from evidence of actual user performance.

**Keywords:** Human-computer interaction; user experience; warranty management; interface design; progressive disclosure; local data.

# 2. High-Level Design

## 2.1 Design objective and evidence base

The central design question is: **How can a small personal warranty application help a user register, retrieve, and interpret warranty information with little effort and a clear understanding of what is saved?** The intended users remain the student and young professional represented in Part 2. The design focuses on their interactions with information, rather than on a novel expiration algorithm.

The supplied Part 2 document reports two semi-structured interviews conducted on November 9, 2026 [S1]. P01 described fragmented purchase information, preferred finding products by name, and wanted a short form with optional details hidden initially. P02 emphasized earlier appliance warnings, category filters, and an optional place for after-sales contact information. Both wanted calculated expiration dates, visible warnings, and exportable records. These are reported requirements-discovery findings, not observations of the finished interface. No new participant study is claimed in this report.

The resulting priorities are quick registration, understandable status, efficient retrieval, and controlled recovery. Four required fields balance the participants' differing preferences: product name, category, purchase date, and warranty duration. Brand remains optional. A seven-day reminder is the initial default, and the user can change it per product. These are design decisions to be evaluated, not preferences established for a wider population.

The interface uses consistent language and explicit feedback to make actions understandable [1, 2]. The design also separates three kinds of evidence: interview findings motivate requirements; static snapshots document the interface design; software checks establish selected technical behaviors. Only a later user study can establish task speed, satisfaction, or comparative usability [3].

## 2.2 System-level structural design

![Figure 1. System-level structure: user, browser interface, interaction logic, browser storage, and user-controlled backup files.](../../assets/diagrams/01-structure.png)

**Figure 1. System-level structural diagram.** Arrows represent interaction or data exchange. The browser boundary contains the running application; downloaded backup files remain outside it.

WarrantyMate uses HTML, CSS, and JavaScript. Dashboard, My Products, Add Product, and Warranty Details organize the principal tasks. Backup is a supporting utility, and Design Previews contains the limited Level 2 concepts. Product-specific editing and deletion remain close to the selected record.

The presentation layer renders navigation, fields, status labels, messages, and dialogs. An interaction controller coordinates actions and feedback. Shared rules validate records and derive estimated dates and status consistently across views. Persistence reads and writes localStorage; the file workflow exports JSON or CSV and validates incoming JSON before replacement.

Browser storage belongs to the application's origin and browser profile [5]. The host serves application files; warranty records are not sent to an application server. Another device or deployment address therefore does not retrieve previous records automatically. Backup guidance explains this boundary at the point where users decide how to retain their work.

This structure gives one student a manageable implementation and gives evaluators recognizable tasks with observable completion states. It covers local records and interaction without implying document upload, account management, or background notification delivery.

## 2.3 System-level behavioral design

![Figure 2. Overall interaction flow with validation, save feedback, retrieval, deletion confirmation, and backup restoration.](../../assets/diagrams/02-behavior.png)

**Figure 2. System-level behavioral diagram.** Decision branches distinguish valid input, cancellation, successful persistence, and recoverable failure.

On entry, the application loads existing records and shows either an overview or a meaningful empty state. Demonstration records are optional and clearly fictional. A new user can add a product directly without first creating an account or loading the demonstration.

The registration path is: open Add Product, enter the required information, inspect the calculated expiration preview, and save. Valid input is written locally before success is announced. Invalid input keeps the form visible and identifies the fields needing correction. A storage failure must also be presented as a failure, because an optimistic success message would create a false belief that the record is safe.

The retrieval path is: open My Products, search or filter, select a record, and inspect Warranty Details. Search and filters can be combined. A no-results state offers a way to reset the search criteria. Editing returns to the same form structure with existing values, reducing the need to learn a second interaction. Changing a reminder threshold updates the record's classification according to that product's deadline.

Deletion and import introduce additional decision points. Deletion names the selected product and offers Cancel before the destructive action. Import first validates a chosen file, then presents a replacement confirmation with the record count. Invalid files and cancellation leave existing records intact. Export starts a browser download; the message describes that action without claiming that the user has stored a verified backup elsewhere.

## 2.4 Information model and status semantics

A product record stores an identifier, name, category, purchase date, warranty duration in months, reminder threshold in days, and optional descriptive information. Expiration and status are derived from the stored values. Keeping these interpretations consistent is more important to the interface than displaying the calculation itself.

The prototype adds calendar months to the purchase date and clamps an unavailable day to the final day of the target month. For example, January 31 plus one month becomes February 28 in a non-leap year. The interface calls the result an **estimated expiration date** because the stored duration may not capture every term of a seller's warranty. This is an explicit project calculation convention, not a determination of legal eligibility.

Let the remaining days be the difference between the estimated expiration date and today's local calendar date. An item is Expired when that number is negative; Expiring Soon when it is between zero and the product's reminder threshold, inclusive; and Active otherwise. A warranty expiring today is therefore visible as Expiring Soon, including when the reminder threshold is zero. The display includes a date and readable status text so a user can check the interpretation.

## 2.5 Requirement coverage and scope boundaries

Table 1 connects the P2 requirements to the design evidence. Requirement identifiers retain their original meanings [S1]. Level 1 features form the functioning prototype; Level 2 features are visibly labelled previews; Level 3 features remain future work. The level distinction prevents an attractive preview from being mistaken for a completed capability.

**Table 1. Requirements-to-interface traceability.**

| P2 requirement | Design response and location | Use cases |
|---|---|---|
| FR-L1-01: Create product | Four required fields with visible labels; Figure 4 | UC02 |
| FR-L1-02: Calculate expiration | Immediate estimated date beside the form; Figure 4 | UC13 |
| FR-L1-03: Classify warranty | Text status, date, and remaining days; Figures 3, 5, 6 | UC01, UC06, UC09 |
| FR-L1-04: Prioritize warnings | Expiring items receive the main dashboard area; Figure 3 | UC01, UC09 |
| FR-L1-05: Search by name | Visible search with a recoverable no-results state; Figure 5 | UC04 |
| FR-L1-06: Filter and sort | Category/status selectors and expiration ordering; Figure 5 | UC05 |
| FR-L1-07: View details | Dates, duration, status, and optional information; Figure 6 | UC06 |
| FR-L1-08: Edit product | Familiar form prefilled from the selected record | UC07, UC13 |
| FR-L1-09: Confirm deletion | Product-specific confirmation and a Cancel action | UC08 |
| FR-L1-10: Configure reminders | Per-record threshold; in-app warning only; Figure 6 | UC09, UC10 |
| FR-L1-11: Persist locally | Local-save feedback and a clear storage boundary | UC02, UC07 |
| FR-L1-12: Export and restore | JSON/CSV export; validated, confirmed JSON replacement; Figure 7 | UC11, UC12 |
| FR-L1-13: Optional information | Collapsed brand, channel, price, and notes; Figure 4 | UC02, UC07 |
| FR-L1-14: Feedback and responsiveness | Errors, empty states, keyboard controls, mobile layout; Figures 8–9 | All user-facing cases |
| FR-L2-01–03: Limited previews | Category form examples, illustrative timeline, introductory guidance; Figure 10 | Supporting concepts |
| FR-L3-01–03: Future extensions | Email, screenshot recognition, and account-based synchronization are outside this prototype | Future work |

# 3. Static Interface Design

## 3.1 Shared visual and interaction language

The visual design uses a warm neutral background, dark headings, restrained teal actions, and amber warning surfaces. Color reinforces a hierarchy already expressed through titles, text, and grouping. The main action is easy to distinguish from secondary navigation, while destructive actions are separated from ordinary edits. Product names and remaining days receive more emphasis than decorative imagery.

The navigation uses stable, task-oriented labels. Desktop views provide persistent navigation and a broad reading area; narrow screens retain the same vocabulary and reflow the content. Product categories use simple, original icons as orientation aids. The interface does not rely on recognizing an icon to understand an action.

Accessibility objectives include keyboard operation, visible focus, associated field labels, identifiable errors, and status information that does not depend on color. WCAG 2.2 specifies a minimum contrast ratio of 4.5:1 for ordinary text, with a 3:1 exception for large text [4]. Those criteria guide review; this report does not claim comprehensive WCAG conformance or complete assistive-technology testing.

Figures 3–10 are static interface design snapshots aligned with the accompanying implementation. They use fictional demonstration records and a reference date of December 14, 2026; normal use evaluates warranties against the current local date. They document distinct tasks and states, rather than minor cosmetic variations. These designed snapshots are not presented as evidence of an executed browser session.

## 3.2 Snapshot 1: Dashboard and prioritized action

![Figure 3. Dashboard with status summaries and an expiring-first list.](../../assets/screenshots/01-dashboard.png)

**Figure 3. Dashboard. Related requirements: FR-L1-03, 04, 10, and 14; use cases: UC01 and UC09.**

The Dashboard answers the opening question, “Which warranty needs my attention?” Compact totals establish the overall situation, but the primary content is a list of approaching deadlines. Each entry combines a recognizable product name, remaining days, and a text status. Selecting an item leads to its details rather than immediately changing data.

This hierarchy responds to both participants' preference for noticeable expiring products [S1]. It gives summary numbers a supporting role and makes the next action visible. An Add Product action remains available for the separate task of recording a new purchase. When there are no expiring items, a calm explanatory state replaces the warning list; when the collection itself is empty, a first-record action explains how to begin. Whether users understand this hierarchy faster than alternatives remains a question for evaluation.

## 3.3 Snapshot 2: Add Product and progressive disclosure

![Figure 4. Add Product form showing four required fields and a calculated expiration preview.](../../assets/screenshots/02-add.png)

**Figure 4. Add Product. Related requirements: FR-L1-01, 02, 10, 13, and 14; use cases: UC02 and UC13.**

The default form places the four required fields together. Warranty duration is labelled in months, so entering “12” has an explicit meaning. The reminder value is visible and starts at seven days. The estimated expiration preview appears as soon as the date and duration can be interpreted, allowing the user to check a consequence before saving.

Brand, purchase channel, price, and notes are grouped in an optional section. Expanding it does not change which fields are required. This preserves a short entry path for P01 while providing P02 with room for an after-sales contact note. The form's Save and Cancel actions remain distinct. Validation identifies a specific problem and keeps the user's other input. Progressive disclosure is a proposed compromise between detail and initial effort; the report does not assume every user will discover the optional section equally easily.

## 3.4 Snapshot 3: My Products and retrieval

![Figure 5. My Products with search, category and status filters, and expiration sorting.](../../assets/screenshots/03-products.png)

**Figure 5. My Products. Related requirements: FR-L1-03, 05, 06, and 07; use cases: UC03–UC06.**

A visible search box supports P01's name-based retrieval, while category and status controls support P02's organizational preference. Expiration ordering helps users inspect the nearest or latest deadlines. The combined criteria remain visible so that an unexpectedly short list can be explained by the current selections.

Product entries summarize only the information needed to choose a record: identity, category, expiration, and status. Full notes belong in the detail view. Search is case-insensitive and updates the displayed results; it does not ask the user to learn an additional submission step. If nothing matches, the interface describes the empty result and offers a clear reset. The design distinguishes “no matching products” from “no saved products,” because these states require different next actions. This distinction also prevents a filter from appearing to have deleted the collection.

## 3.5 Snapshot 4: Warranty Details and reminder control

![Figure 6. Warranty Details showing dates, status, notes, and a per-product reminder.](../../assets/screenshots/04-details.png)

**Figure 6. Warranty Details. Related requirements: FR-L1-03, 07, 08, 09, 10, and 13; use cases: UC06–UC10.**

The detail screen brings a product's information into one context. The estimated expiration date, remaining days, and status sit together, supported by the purchase date and recorded duration. Optional content appears when available. The user does not have to infer whether an empty optional label means missing information or an application error.

An Adjust Reminder action opens the editable record with the reminder field as the relevant destination. This allows an appliance to use a thirty-day threshold without imposing the same interval on every digital device. The interface explains that reminders are visible in the application. It does not promise an email or an alert when the website is closed.

Edit preserves the existing information for correction. Delete opens a separate confirmation naming the item, making the consequence specific. Cancel leaves the product unchanged. These controls support the user retaining responsibility for the record and its interpretation.

## 3.6 Snapshot 5: Backup, export, and restoration

![Figure 7. Backup controls and a validated JSON replacement confirmation.](../../assets/screenshots/05-backup.png)

**Figure 7. Backup and restore. Related requirements: FR-L1-11, 12, and 14; use cases: UC11 and UC12.**

The Backup screen distinguishes a JSON backup, which the application can restore, from a CSV export intended for spreadsheet viewing. The explanation appears beside the controls so the user can choose the suitable format before downloading. A note explains that local saving does not synchronize devices [5].

Selecting a JSON file starts validation, not immediate replacement. The confirmation identifies how many incoming records will replace the present collection, and Cancel remains available. A malformed file produces an actionable error without changing saved data. This sequence addresses the concern that recovery itself could destroy useful records.

The workflow is deliberately explicit because import has consequences beyond an ordinary field edit. Its feedback is also bounded: the application can report that a download was started, but cannot know whether a user preserved it on another device. The design therefore avoids equating an export click with a complete backup strategy.

## 3.7 Snapshot 6: Mobile layout

![Figure 8. Responsive Dashboard at a narrow mobile viewport.](../../assets/screenshots/06-mobile.png)

**Figure 8. Mobile Dashboard. Related requirement: FR-L1-14; use cases: UC01, UC03, and UC09.**

The mobile view preserves the same task order and terminology while stacking content vertically. Products and warnings remain readable without shrinking a wide desktop table. Navigation and action labels stay visible, and the layout gives interactive controls room for touch input.

This design serves a realistic context: checking a warranty while standing near an appliance or looking at an order on a phone. The desktop and mobile versions share the same product model, so resizing the interface does not introduce a separate set of records. A responsive design snapshot illustrates one proposed narrow layout only; device coverage and accessibility still require broader testing. Particular attention should be paid to the on-screen keyboard, date input, long product names, and dialog placement.

## 3.8 Snapshot 7: Recoverable input errors

![Figure 9. A validation state that identifies the incorrect field and preserves other entered information.](../../assets/screenshots/07-validation.png)

**Figure 9. Validation and recovery. Related requirements: FR-L1-01, 02, 08, and 14; use cases: UC02 and UC07.**

The validation state demonstrates behavior that is often invisible in a successful-path screenshot. The user receives a specific explanation near the relevant input instead of a generic failure. The form retains valid values, avoiding the frustration of reconstructing an entire record. Feedback uses words as well as styling.

A zero or negative warranty duration cannot produce a saved expiration estimate. Reminder days must be a nonnegative integer. The same principles apply when editing and importing records: correction should be possible, and the user should not be told that invalid data was saved. Error prevention and recovery are substantive parts of the interaction design, not decorative additions to the form [2].

## 3.9 Snapshot 8: Clearly labelled Level 2 previews

![Figure 10. Design Previews: category form concepts, illustrative timeline, and first-use guidance.](../../assets/screenshots/09-explore.png)

**Figure 10. Level 2 design previews. Related requirements: FR-L2-01, 02, and 03.**

The preview area shows how category-specific registration, an expiration timeline, and introductory guidance could develop. The label identifies these as partial design demonstrations. Example timeline entries do not imply complete navigation or live synchronization with all records.

Keeping these concepts together makes the P2 commitments inspectable without placing an unfinished feature inside the main task path. It also separates future design questions from the existing record workflow. For example, a later evaluation can test whether a timeline improves deadline comprehension before effort is spent making it fully interactive. Email, screenshot recognition, and cross-device synchronization are not represented as working controls.

# 4. Alternative Designs

## 4.1 Alternative A: A spreadsheet-first workspace

![Figure 11. Rejected alternative A: a dense table as the main workspace.](../../assets/screenshots/10-alternative-table.png)

**Figure 11. Alternative A. This is a constructed design alternative, not a screenshot of another product. Compare Figures 3 and 5.**

The first alternative places product identities, categories, dates, durations, statuses, and actions in a wide table. Search and sorting sit above the table, and multiple rows are visible at once. This arrangement could benefit users who regularly compare many records and prefer high information density. It also offers a direct path toward future bulk operations.

It was not chosen as the default because the P2 evidence emphasizes recognizing urgent warranties and quickly finding one product. A wide table assigns similar visual weight to urgent dates and optional descriptive information, and it introduces pressure to scroll horizontally on smaller screens. Those are anticipated design risks, not measured failures of the alternative.

The selected design retains structured retrieval in My Products but uses a prioritized Dashboard and a separate detail view. The compromise gives warnings a prominent opening position while allowing deliberate inspection of the whole collection. A table could remain a future optional desktop mode if testing shows a need among users with larger collections. Rejecting it as the default does not imply it is unsuitable for every user or task.

## 4.2 Alternative B: A mandatory multi-step registration wizard

![Figure 12. Rejected alternative B: a mandatory registration wizard with separate steps.](../../assets/screenshots/11-alternative-wizard.png)

**Figure 12. Alternative B. This is a constructed design alternative. Compare Figure 4.**

The second alternative divides entry into steps for product identity, warranty dates, optional details, and review. A progress indicator gives each step a clear place. This approach could help an unfamiliar user concentrate on one topic at a time and could accommodate substantially more complex future records.

For the present four-field baseline, a mandatory wizard adds transitions and separates information that users may want to check together. Correcting a purchase date while reviewing an expiry estimate may require moving backward. It also creates a draft state across steps and additional decisions about cancellation and recovery. These costs would need justification through observation of real users.

The selected single-screen form keeps essential inputs and the estimate in one view. Optional details are disclosed on demand, giving guidance without making every returning user repeat a sequence. Introductory hints remain possible for first use. The decision is based on the limited scope and reported preference for concise entry, not on an invented comparison of completion times.

## 4.3 Decision comparison and remaining uncertainty

**Table 2. Comparison of substantial design choices.**

| Design issue | Alternative | Selected approach | Reason and evaluation question |
|---|---|---|---|
| Opening information hierarchy | Dense table with equal-weight columns | Expiring-first Dashboard plus focused retrieval | Does the user identify the next deadline correctly without searching the whole collection? |
| Product registration | Mandatory sequence of separate screens | One concise form with optional details | Can a first-time user complete the four required fields and understand the estimate? |
| Reviewing detailed information | Many fields visible in every row | Summary entries linked to one product's details | Is an extra selection acceptable in exchange for clearer initial scanning? |
| Support for unfamiliar users | Guidance embedded in mandatory steps | Local labels, examples, and limited onboarding preview | Are optional details and reminder behavior discoverable without instruction? |

These alternatives concern task structure and information architecture, rather than a color change. Both remain plausible options. The selected approach is a testable design hypothesis aligned with the available interviews and the single-student development scope.

# 5. Annotated Resources and References

The following six references combine books, a conference paper, a web standard, technical documentation, and an existing open-source system. Each annotation contains 50–80 words, excluding its bibliographic entry and link. All web resources were checked on December 14, 2026.

## [1] The Design of Everyday Things: Revised and Expanded Edition

Norman, D. A. (2013). *The Design of Everyday Things: Revised and Expanded Edition*. Basic Books.

[Source](https://jnd.org/books/the-design-of-everyday-things-revised-and-expanded-edition/)

Norman explains how discoverability, signifiers, feedback, and conceptual models shape understandable interactions. WarrantyMate applies these ideas through explicit action labels, a visible expiration preview, and immediate save feedback. The book also supports treating predictable mistakes as design opportunities. It provides a conceptual foundation rather than evidence that this particular prototype is usable; that judgment requires observing intended users completing realistic tasks.

## [2] Enhancing the explanatory power of usability heuristics

Nielsen, J. (1994). *Enhancing the explanatory power of usability heuristics*. Proceedings of the SIGCHI Conference on Human Factors in Computing Systems (CHI '94), pp. 152–158. ACM.

[Source](https://doi.org/10.1145/191666.191729)

[Author's bibliographic confirmation](https://www.nngroup.com/articles/ten-usability-heuristics/) · [Original paper text](https://static.aminer.org/pdf/PDF/000/089/679/enhancing_the_explanatory_power_of_usability_heuristics.pdf)

This conference paper analyzes how usability heuristics explain previously identified interface problems. Its treatment of visible status, user control, error prevention, and recognition informs WarrantyMate's design review. Specific applications include readable warranty labels, cancellable confirmation dialogs, and search recovery controls. Heuristics are used to identify plausible risks, not to replace participant testing or justify an unsupported claim of measured improvement.

## [3] Designing the User Interface: Strategies for Effective Human-Computer Interaction

Shneiderman, B., Plaisant, C., Cohen, M., Jacobs, S., Elmqvist, N., and Diakopoulos, N. (2016). *Designing the User Interface: Strategies for Effective Human-Computer Interaction*. 6th edition. Pearson. Published April 20, 2016; copyright 2017.

[Source](https://www.pearson.com/en-us/subject-catalog/p/Shneiderman-Designing-the-User-Interface-Strategies-for-Efective-Human-Computer-Interaction-6th-Edition/P200000003485?view=educator)

This textbook connects interface principles with design processes, expert review, and usability testing. It supports organizing WarrantyMate around predictable tasks and evaluating the resulting interactions systematically. The planned study therefore examines completion, mistakes, interpretation, and subjective ease across a complete workflow. The source is broad HCI guidance; the particular participant targets and task thresholds in this report are project decisions, not findings quoted from the book.

## [4] Web Content Accessibility Guidelines (WCAG) 2.2

World Wide Web Consortium (2024). *Web Content Accessibility Guidelines (WCAG) 2.2*. W3C Recommendation, December 12, 2024.

[Source](https://www.w3.org/TR/2024/REC-WCAG22-20241212/)

WCAG supplies testable accessibility criteria for web content. Relevant design checks include keyboard operation, visible focus, sufficient contrast, meaningful labels, error identification, reflow, and communicating status without color alone. WarrantyMate uses these criteria to guide interface construction and review. A small set of automated and manual checks cannot establish full conformance, so this report treats accessibility as an explicit design objective with remaining evaluation work.

## [5] Window: localStorage property

MDN contributors (n.d.). *Window: localStorage property*. MDN Web Docs. Accessed December 14, 2026.

[Source](https://developer.mozilla.org/en-US/docs/Web/API/Window/localStorage)

The official API documentation explains origin-specific browser storage, persistence across sessions, private browsing behavior, and possible access failures. These constraints directly affect the user's mental model of saving. WarrantyMate therefore distinguishes local saving from backup, explains that devices do not synchronize, and reports storage failures. JSON export provides a portable copy, while serving the app over HTTP avoids relying on undefined behavior for local file URLs.

## [6] Warracker: Open-source warranty tracker

Warracker contributors (n.d.). *Warracker: Open-source warranty tracker*. Official GitHub repository. Accessed December 14, 2026.

[Source](https://github.com/sassanix/Warracker)

Warracker provides a relevant comparison through centralized warranty records, document storage, search, and proactive alerts. Its broader scope helps define what a small course prototype should prioritize. WarrantyMate uses this project as a functional reference while implementing its own browser-only interface and storage model. No Warracker code or visual assets are incorporated; the reference acknowledges prior work without implying identical functionality or affiliation.

## Supplementary project sources

[S1] Zhao Wendi. (2026, November 18). *WarrantyMate: Project Part 2 — Requirements Discovery and Specification*. User-supplied course document. Its reported interview findings, personas, use cases, and numbered requirements form the project baseline. The interviews have not been independently re-verified for this design report.

[S2] *Project Part 3 design assignment*. User-supplied image. The individual-project requirements are an abstract of 100–120 words, system structural and behavioral diagrams, at least four interface snapshots, at least one alternative design, and at least four annotated references of 50–80 words each.

# Appendix A. Planned Usability Evaluation

## A.1 Purpose and procedure

A small formative study should examine whether the selected interactions support their intended tasks. Recruit three to five volunteers who manage personal electronics or appliances, with a mixture of student and working-adult perspectives. Explain the purpose, obtain agreement to participate, and use fictitious product records rather than private receipts. This sample is a practical plan for the individual project, not a representative population study.

Use identical fictional data and task instructions. Ask participants to think aloud without directing their actions. Record unaided completion, time, errors, recovery, and their interpretation of the result. Request a task-ease rating from 1 (very difficult) to 7 (very easy). This project-specific rating is not a validated standardized questionnaire.

**Table A1. Proposed tasks and diagnostic criteria. Targets are planning goals, not achieved results.**

| Task | Observable evidence | Initial design target |
|---|---|---|
| Register fictional headphones with a twelve-month warranty | Saved values and understood expiration estimate | Complete without assistance within 90 seconds |
| Find a named product among twenty sample records | Correct product reached through search or filtering | Find the intended record within 30 seconds |
| Identify the next item requiring attention | Correct item, status, and remaining days stated | Interpret all three correctly without a hint |
| Change an appliance reminder from seven to thirty days | Correct record updated; resulting status understood | Complete without changing unrelated fields |
| Export JSON and attempt restoration | Correct format chosen; replacement consequence explained | No unintended loss; explicit confirmation understood |
| Start deleting a product, then cancel | Product remains available | Cancellation succeeds without uncertainty |

## A.2 Analysis and iteration

Report individual outcomes and descriptive summaries. Classify observed problems as blocked tasks, incorrect results, recoverable delays, or minor hesitation. Separate participant comments from interpretation, revise task-blocking problems first, and repeat affected tasks after changes.

Compare alternatives using equivalent content in a separate planned study. Until observed, their relative benefits remain design hypotheses. The P2 interviews support discovery; only prototype testing can provide evidence about actual task performance.

# Appendix B. Verification, Reproducibility, and Limitations

The accompanying repository supplies application source, reusable design assets, sample data, test materials, and instructions for local use and GitHub deployment. Date calculations, classification boundaries, import validation, and record transformations can be checked independently of the visual interface. Browser review should additionally cover navigation, focus, form recovery, confirmation dialogs, responsive layout, and actual file downloads.

A successful software test demonstrates the behavior covered by its assertions. It cannot establish that users understand a reminder, discover a control, or trust a save message. Similarly, a static interface snapshot documents a visual design state; it is not proof of browser compatibility or accessibility conformance. Executed checks and checks still awaiting a browser environment are distinguished in the repository verification notes.

The present scope has material boundaries. Warranty dates are estimates from entered data; reminders are visible when the app is open; records remain in one browser origin unless exported and restored. There is no background email, OCR, account service, or automatic synchronization. Two reported interviews are too few to support broad claims about consumers, and no participant usability outcomes or satisfaction scores are invented here.

# Appendix C. AI Assistance and Authorship Transparency

This deliverable was prepared with substantial AI assistance in organizing the design report, researching and summarizing references, proposing interface decisions, drafting prototype code and documentation, preparing diagrams and design assets, and developing verification materials. The supplied Part 2 document was the source of prior interview findings; the assistant did not conduct those interviews. The student should review the final content, verify that it accurately represents their work, and follow the course's applicable disclosure requirements before submission. This statement does not claim that the new code, figures, or report were produced without assistance.
