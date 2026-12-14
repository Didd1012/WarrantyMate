# Testing and verification

## What counts as evidence

This project separates software checks, interface design inspection, and participant research. The dated [validation record](validation-results.md) is the source for what was actually executed. The checklist below is a repeatable verification plan; a listed case is not automatically a passed test.

The repository does not claim that CI or GitHub Pages has run remotely before you upload it. It also does not infer browser execution from a design snapshot. Any unexecuted browser checks should remain marked as such in the validation record.

## Core logic tests

Install Node.js 20 or later, enter the repository root, and run:

```bash
npm test
```

No npm dependency install is needed. The command runs `tests/core.test.mjs` through Node's built-in test runner. The suite targets consequential boundaries: month-end and leap-day calculations, date-relative status, form validation, combined filtering/sorting, backup validation, and safe exports. Inspect the actual test file and runner output for the definitive case list and outcome.

The CI workflow repeats `npm test` on Node 22 and 24 for pushes and pull requests. The Pages workflow also checks the core tests before building its runtime-only artifact.

## Browser setup

Start `npm start` and open `http://localhost:4173`. Use a separate test browser profile to keep test records apart from personal records. Record browser version, operating system, viewport, date, and whether storage is permitted. Test at a desktop size such as 1440 × 900 and a narrow viewport such as 390 × 844. These sizes are review targets, not a claim of universal device coverage.

If `scripts/verify_ui.py` is included, read its header for required Python/browser dependencies and execution arguments. Its presence does not imply that it ran successfully in the generation environment; check the validation record before reporting any automated browser result.

## Functional browser acceptance tasks

| ID | Action | Expected result |
| --- | --- | --- |
| B01 | Open a clean profile. | Meaningful empty state; no unrequested sample data. |
| B02 | Load demonstration data through the interface. | Fictional records appear after the user's action; useful statuses are visible. |
| B03 | Submit an incomplete form. | Field-level guidance appears; entered valid values remain; no record is saved. |
| B04 | Add a valid four-field product. | A single record is saved; calculated date and confirmation are understandable. |
| B05 | Edit dates and reminder period. | Preview, details, list state, and counts reflect saved values. |
| B06 | Combine a name query, category, status, and sort. | Results match all active conditions and expiry ordering. |
| B07 | Search a nonexistent name, then clear it. | Recoverable no-results state; original collection remains. |
| B08 | Request deletion, cancel, then confirm in a second attempt. | Cancel retains the record; confirmation removes exactly the selected record. |
| B09 | Reload after a successful save. | Records return in the same profile and origin. |
| B10 | Export JSON and CSV. | Files download with expected values; JSON can be restored. |
| B11 | Select `data/invalid-backup.json`. | Format/value error appears; current records are unchanged. |
| B12 | Select a valid backup and cancel replacement. | Preview shows effect; cancel preserves current data. |
| B13 | Confirm a valid replacement. | Collection matches the file; repeated IDs or malformed records are not accepted. |
| B14 | Simulate blocked or full storage in a controlled test environment. | Clear failure feedback; no false persistent-save success message. |
| B15 | Inspect design previews. | Level 2 concepts are visibly distinguished from working record-management features. |

## Accessibility and layout review

| ID | Review | Evidence to record |
| --- | --- | --- |
| A01 | Use Tab, Shift+Tab, Enter, and Space for the main tasks. | Focus visibility, logical order, and any unreachable action. |
| A02 | Open and close deletion/import dialogs. | Initial focus, keyboard containment, escape/cancel behavior, focus restoration. |
| A03 | Inspect labels, required indicators, and error associations. | Accessible names and descriptions in browser tools; screen-reader behavior if tested. |
| A04 | Review status without color. | Status words and dates remain understandable. |
| A05 | Inspect narrow layouts and browser zoom. | Clipping, horizontal scrolling, obscured controls, and reading order. |
| A06 | Check key text and control contrast pairs. | Exact foreground/background values and calculated ratios. |
| A07 | Test result and save/error announcements. | Relevant assistive-technology output; no disruptive focus changes. |

Do not convert a small successful checklist into a claim of full accessibility conformance. Record the specific browser and assistive-technology combinations used.

## Date and storage scenarios

Check month-end clamping (31 January → 28/29 February), leap-day plus twelve months, expiry today, the first day after expiry, the reminder threshold boundary, and a zero-day reminder. Product dates are calendar dates; status should not change simply because UTC and local dates differ near midnight.

Test an import containing duplicate IDs, an unsupported category, an impossible date, a future purchase date, excessive field length, invalid numeric values, an unsupported schema, and mixed valid/invalid records. All-or-nothing validation must leave existing data intact on rejection. For CSV, check names containing commas, quotes, newlines, and spreadsheet formula prefixes.

## Reporting a failure

Record the expected behavior, observed behavior, minimal reproduction, environment, and whether any data changed. Use fictional input and the repository's issue template. If a behavior is fixed, rerun the focused failing case and related boundary checks rather than claiming every possible workflow has been retested.

## Participant evaluation

The [usability protocol](usability-study.md) collects task outcomes, time, errors, and comments with informed participation. Software tests cannot produce those results. Preserve blank study tables until participants actually perform the tasks.
