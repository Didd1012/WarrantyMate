# Reproducing the deliverables

## Run the app and its core tests

Install Node.js 20 or later, open a terminal in the repository, then run:

```bash
npm start
```

Open `http://localhost:4173`. In another terminal:

```bash
npm test
```

The application does not need npm dependencies. A Python static server is an alternative: `python -m http.server 4173`. Use HTTP rather than opening the module-based HTML directly as a local file.

## Rebuild the design report

The source is [report/design-report.md](report/design-report.md). Prebuilt public PDF and DOCX are included, so rebuilding is optional. The document tooling versions below are the versions used to produce the deliverables:

```bash
python -m pip install -r requirements-docs.txt
python scripts/build_report.py
```

The builder writes `docs/report/design-report.pdf` and `.docx`. Linux Liberation fonts are used when available; PDF core fonts are the fallback. Font differences can change pagination. Word can also paginate differently from the PDF because its layout depends on installed fonts.

The optional `--academic` mode accepts a student number explicitly and an output directory. Student identifiers are not hard-coded in the repository. Keep any such output outside a public repository, and review its cover before submission.

## Regenerate figures

The editable design SVGs are in `assets/design/`; the PNGs used by the report are in `assets/screenshots/`. They are original design mockups, not browser screenshots.

```bash
python scripts/generate_design_snapshots.py
```

The system diagrams have Graphviz, Mermaid, SVG and PNG sources. Install Graphviz separately to regenerate the Graphviz-based versions:

```bash
python scripts/generate_diagrams.py
```

The sample state is fixed at **14 December 2026**. Normal application sessions calculate statuses using the current local date. All sample products and brands are fictional.

## Optional browser verification

```bash
python -m pip install -r requirements-ui.txt
python -m playwright install chromium
python scripts/verify_ui.py --capture
```

The optional script was not run in the preparation environment; see [validation-results.md](validation-results.md). It uses its own disposable browser profile, not the user's normal browsing session. Captures, downloaded fixtures and machine-readable results go to `test-results/`, which is ignored by Git.

## Check the repository package

```bash
python scripts/audit_repo.py
```

The audit verifies local document links, mandatory assets, sample schema, file integrity, and obvious private-source/credential mistakes. It can inspect public PDF text through PyMuPDF or `pdftotext`. It is a packaging check, not a browser acceptance test or a complete security audit.
