# References and annotated use

The following sources informed the design report. Annotation word counts exclude bibliographic entries and URLs. Web sources were checked on 14 December 2026. These references support the design rationale; they are not evidence that this prototype has been tested with users.

## [1] The Design of Everyday Things: Revised and Expanded Edition

Norman, D. A. (2013). *The Design of Everyday Things: Revised and Expanded Edition*. Basic Books.

Source: [Book](https://jnd.org/books/the-design-of-everyday-things-revised-and-expanded-edition/)

Norman explains how discoverability, signifiers, feedback, and conceptual models shape understandable interactions. WarrantyMate applies these ideas through explicit action labels, a visible expiration preview, and immediate save feedback. The book also supports treating predictable mistakes as design opportunities. It provides a conceptual foundation rather than evidence that this particular prototype is usable; that judgment requires observing intended users completing realistic tasks.

Annotation: 61 words.

## [2] Enhancing the explanatory power of usability heuristics

Nielsen, J. (1994). *Enhancing the explanatory power of usability heuristics*. Proceedings of the SIGCHI Conference on Human Factors in Computing Systems (CHI '94), pp. 152–158. ACM.

Source: [Conference paper](https://doi.org/10.1145/191666.191729)

This conference paper analyzes how usability heuristics explain previously identified interface problems. Its treatment of visible status, user control, error prevention, and recognition informs WarrantyMate's design review. Specific applications include readable warranty labels, cancellable confirmation dialogs, and search recovery controls. Heuristics are used to identify plausible risks, not to replace participant testing or justify an unsupported claim of measured improvement.

Annotation: 60 words.

## [3] Designing the User Interface: Strategies for Effective Human-Computer Interaction

Shneiderman, B., Plaisant, C., Cohen, M., Jacobs, S., Elmqvist, N., and Diakopoulos, N. (2016). *Designing the User Interface: Strategies for Effective Human-Computer Interaction*. 6th edition. Pearson. Published April 20, 2016; copyright 2017.

Source: [Book](https://www.pearson.com/en-us/subject-catalog/p/Shneiderman-Designing-the-User-Interface-Strategies-for-Efective-Human-Computer-Interaction-6th-Edition/P200000003485?view=educator)

This textbook connects interface principles with design processes, expert review, and usability testing. It supports organizing WarrantyMate around predictable tasks and evaluating the resulting interactions systematically. The planned study therefore examines completion, mistakes, interpretation, and subjective ease across a complete workflow. The source is broad HCI guidance; the particular participant targets and task thresholds in this report are project decisions, not findings quoted from the book.

Annotation: 66 words.

## [4] Web Content Accessibility Guidelines (WCAG) 2.2

World Wide Web Consortium (2024). *Web Content Accessibility Guidelines (WCAG) 2.2*. W3C Recommendation, December 12, 2024.

Source: [Web standard](https://www.w3.org/TR/2024/REC-WCAG22-20241212/)

WCAG supplies testable accessibility criteria for web content. Relevant design checks include keyboard operation, visible focus, sufficient contrast, meaningful labels, error identification, reflow, and communicating status without color alone. WarrantyMate uses these criteria to guide interface construction and review. A small set of automated and manual checks cannot establish full conformance, so this report treats accessibility as an explicit design objective with remaining evaluation work.

Annotation: 65 words.

## [5] Window: localStorage property

MDN contributors (n.d.). *Window: localStorage property*. MDN Web Docs. Accessed December 14, 2026.

Source: [Technical documentation](https://developer.mozilla.org/en-US/docs/Web/API/Window/localStorage)

The official API documentation explains origin-specific browser storage, persistence across sessions, private browsing behavior, and possible access failures. These constraints directly affect the user's mental model of saving. WarrantyMate therefore distinguishes local saving from backup, explains that devices do not synchronize, and reports storage failures. JSON export provides a portable copy, while serving the app over HTTP avoids relying on undefined behavior for local file URLs.

Annotation: 66 words.

## [6] Warracker: Open-source warranty tracker

Warracker contributors (n.d.). *Warracker: Open-source warranty tracker*. Official GitHub repository. Accessed December 14, 2026.

Source: [Related open-source system](https://github.com/sassanix/Warracker)

Warracker provides a relevant comparison through centralized warranty records, document storage, search, and proactive alerts. Its broader scope helps define what a small course prototype should prioritize. WarrantyMate uses this project as a functional reference while implementing its own browser-only interface and storage model. No Warracker code or visual assets are incorporated; the reference acknowledges prior work without implying identical functionality or affiliation.

Annotation: 63 words.

## Project source material

The sources below were supplied for the coursework and were used as provided. They are not distributed in this public repository.

- **[S1] WarrantyMate: Project Part 2 — Requirements Discovery and Specification.** User-supplied CST_P2_赵文帝.docx; reports two interviews dated November 9, 2026. Used as supplied, without independently re-verifying interviews.

- **[S2] Project Part 3 design assignment.** User-supplied image (Figure 2 in the request). Specifies sections 0–5, abstract100–120 words, at least4 interface snapshots,1 alternative,4 annotations50–80 words for one student.

## Deployment documentation

- GitHub. [Using custom workflows with GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages). Explains the artifact and deployment pattern used by this repository.
- GitHub. [Configuring a publishing source](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site). Supports the setup instructions in the upload guide.

The implementation does not incorporate Warracker source code or visual assets. Referenced external works retain their own copyrights and licenses.
