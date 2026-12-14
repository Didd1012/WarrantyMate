# Contributing to WarrantyMate

WarrantyMate is a small HCI coursework project. Contributions should make warranty tasks easier to understand and complete while keeping the application straightforward to run.

## Start with the user problem

Describe the situation, current difficulty, proposed behavior, and how you would know it improved. For interface changes, include desktop and mobile screenshots with fictional records. Read [Requirements](docs/requirements.md) before changing scope. Email, OCR, and synchronization are future features; they require an explicit design decision because they change architecture and data handling.

## Local workflow

1. Create a branch for the change.
2. Start the application with `npm start` and open `http://localhost:4173`.
3. Keep pure validation/date/data behavior in `src/core.js` and interface behavior in `src/app.js`.
4. Run `npm test`. Add a focused regression check when changing a consequential rule or fixing a bug.
5. Check the affected task with keyboard controls and a narrow viewport.
6. Update the relevant documentation, then open a pull request.

No dependency install or build step is required for the current runtime. If a contribution introduces a dependency, explain why it is needed and document its license and effect on offline/local use.

## Data and screenshots

Use fictional products, contact information, and notes. Do not commit personal JSON backups, real receipts, interview recordings, access tokens, or the private course-submission report. The prepared public report omits the student's number. Public repository contents remain public even when a Pages deployment stages only runtime files.

## Review criteria

A change should preserve understandable status labels, explicit destructive-action confirmation, accessible controls, visible focus, useful empty/error states, and honest feedback when saving fails. Tests should target behavior or boundaries, not merely repeat the implementation. Record unresolved accessibility or browser limitations without claiming certification.

## Licensing

By submitting original contributions, you agree that they may be included under the repository's MIT license. Identify third-party code or assets and their licenses in the pull request. Do not copy code from a related project solely because its interface looks useful.
