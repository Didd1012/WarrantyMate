# Verification record

Prepared on **14 December 2026** for WarrantyMate 1.0.0. This record distinguishes executed software checks from checks that need an actual browser or participants.

## Executed checks

| Check | Observed result | Scope |
|---|---|---|
| Core automated tests | **11 passed, 0 failed** | Node.js v24.24.0; `npm test` |
| JavaScript syntax | Passed | `src/app.js`, `src/core.js`, and `src/server.mjs` |
| Local development server | Passed | HTML, CSS and both application modules returned HTTP 200 with the expected MIME type; a missing file returned HTTP 404 |
| Sample backup | Accepted, 6 records | Validated using the same `validateBackup()` function used by the app |
| Invalid backup | Rejected | An impossible purchase date and zero-month duration; no valid replacement collection is returned |
| Reference-date consistency | Passed | On 2026-12-14 the sample contains 2 Active, 3 Expiring Soon and 1 Expired record |
| Report word limits | Passed | Abstract: 110 words; six reference annotations: 61, 60, 66, 65, 66 and 63 words |
| Python tooling syntax | Passed | Report builder, design generators and optional browser-check script compile |
| GitHub workflow syntax | Parsed successfully | CI and Pages YAML; remote Actions jobs have not been run |
| Repository packaging audit | **7/7 checks passed** | Required files, relative links, public-content scan, figure integrity and fixtures |
| PDF and Word structure | Passed | 26-page PDF; both formats contain all required sections and 12 embedded figures |
| Code/design review | Completed | Requirement traceability, escaping, cancellation, persistence order, import confirmation and preview labels reviewed against source |

The eleven core tests cover month-end and leap-year dates, invalid calendar dates, calendar-day differences, threshold boundaries, field validation, JSON round trips, all-or-nothing backup validation, UTF-8 backup size limits, combined search/filter/sort, CSV quoting/formula handling, and demo consistency.

## Corrections made during review

The review found and addressed a backup size mismatch for multibyte notes, a missing reset control when filters still produced results, an unsaved-form risk during history navigation, a mismatch between preview and submission parsing, and overly small mobile text. Saved and exported JSON now share the same byte limit, and memory changes follow successful persistence. Source inspection also confirmed that user-provided strings are escaped before insertion into HTML.

These findings concern the implementation and do not establish that people will understand the interface. The accompanying study protocol remains a plan.

## Browser checks not executed

An installed Chromium executable was not available in the preparation environment, its download was blocked, and the remote browser could not access the local preview server. Therefore **no browser end-to-end pass, pixel-level layout verification, real file-download validation, screen-reader result, or comprehensive WCAG conformance is claimed**.

The figures in `assets/screenshots/` are **original high-fidelity static design snapshots**, generated from editable SVG designs. They use the implementation's tasks, field meanings and fictional data; they are not screen captures of an executed browser session and are not intended to be pixel-identical to every responsive layout.

An optional smoke-check script is supplied at [scripts/verify_ui.py](../scripts/verify_ui.py). Its syntax was checked, but its browser assertions have not yet been executed. Run it in a browser-capable environment:

```bash
python -m pip install -r requirements-ui.txt
python -m playwright install chromium
python scripts/verify_ui.py --capture
```

It uses a fresh browser context, a temporary local HTTP server and fictional records. It exercises registration, validation, reload persistence, reminders, filters, downloads, invalid import, cancelled and confirmed restoration, deletion, draft cancellation, mobile overflow and preview labels. Results are written to `test-results/`; actual captures stay separate from the report's design snapshots. Treat any script failure as an issue to investigate, not as a completed check.

## Manual acceptance still required

Use [TESTING.md](TESTING.md) to check desktop and mobile layouts, keyboard-only interaction, date inputs, focus restoration, unsaved navigation including browser Back/Forward, actual JSON/CSV downloads, storage denial, long names, and import recovery. User understanding, task times and satisfaction require the planned participant study in [usability-study.md](usability-study.md).
