# WarrantyMate

**Keep warranty details together. See what needs attention next.**

A responsive, browser-based warranty manager developed as a single-student Human–Computer Interaction project. The design emphasizes quick entry, understandable status, easy retrieval, and deliberate recovery from mistakes.

[简体中文](README.zh-CN.md) · [Requirements](docs/requirements.md) · [User study protocol](docs/usability-study.md) · [Upload to GitHub](docs/github-upload.zh-CN.md)

![WarrantyMate dashboard with clearly labelled warranty statuses and approaching deadlines](assets/screenshots/01-dashboard.png)

Interface design snapshots use fictional demonstration records. Their displayed dates are fixed for the design report; the running app uses the current date on your device. The report and validation record identify how each figure was produced.

## What you can do

| Area | Working interactions |
| --- | --- |
| Dashboard | Read Active, Expiring Soon, and Expired counts; open approaching deadlines; start a new record. |
| Add Product | Enter four required fields, preview the estimated end date, and optionally add brand, purchase channel, price, and notes. |
| My Products | Search by name, combine category and status filters, change expiry order, and open a record. |
| Warranty Details | Read dates and notes, change the reminder threshold, edit a record, or confirm its deletion. |
| Backup & Restore | Export JSON or CSV, validate a JSON file, inspect the replacement preview, and explicitly confirm restoration. |
| Design previews | Explore the Part 2 Level 2 ideas: category-specific layouts, a timeline, and introductory guidance. |

Records are stored in the current browser profile using `localStorage`. The app has no account, backend, analytics, external font, or required image upload. Its reminder is visible **when the application is open**; it does not send email or background push notifications. Dates are calculated estimates and do not establish a manufacturer's coverage decision.

## Run locally

Use Node.js 20 or later; Node.js 24 is a suitable development choice. No npm packages are needed to run the application or its core tests.

From the folder containing `package.json`:

```bash
npm start
```

Open [http://localhost:4173](http://localhost:4173). Keep that terminal open while using the app; press `Ctrl+C` to stop the server.

A Python alternative serves the same static files:

```bash
python -m http.server 4173
```

Serve the folder over HTTP. Opening `index.html` directly through `file://` can prevent browser JavaScript modules from loading and gives inconsistent storage behavior. Use the same address and browser profile to return to your saved records. `localhost` and `127.0.0.1`, different ports, and your deployed website have separate storage.

## Try the demonstration

1. Open a fresh browser profile or use an empty instance.
2. Choose the app's option to load demonstration records. This is an explicit action; your first visit starts empty.
3. Open the approaching-deadline list, then inspect a product's details.
4. Add a product with a past purchase date and a positive warranty duration.
5. Search for its name in My Products and change its reminder period.
6. Export a JSON backup from Backup & Restore.

The optional [example backup](data/example-backup.json) contains only fictional products and fixed dates. Import it only when you intend to replace the current records. It is useful for checking reproducible examples; its statuses naturally change as the current date changes. The [invalid backup](data/invalid-backup.json) is deliberately malformed and should be rejected without changing existing data.

## Test

```bash
npm test
```

The dependency-free Node test suite exercises date boundaries, status classification, product validation, import rejection, filtering, and export behavior. See [Testing](docs/TESTING.md) for browser acceptance tasks and the distinction between automated checks and participant research. Passing software tests is not evidence that users found the design usable.

## Project files

| Path | Purpose |
| --- | --- |
| `index.html`, `styles.css` | Semantic page shell and responsive visual system. |
| `src/app.js` | Routing, rendering, forms, dialogs, storage, and file interactions. |
| `src/core.js` | Date rules, validation, search/filter/sort, and backup/export logic. |
| `src/server.mjs` | Local static development server. |
| `tests/core.test.mjs` | Automated checks for the pure application logic. |
| `assets/screenshots/` | Interface design snapshots and alternative concepts, with provenance in the report. |
| `assets/diagrams/` | System structure and behavior figures, including editable sources where supplied. |
| `data/` | Fictional valid and intentionally invalid backup examples. |
| `docs/` | Requirements, design rationale, data model, privacy, references, and study protocol. |
| `.github/workflows/` | Core-test CI and a GitHub Pages deployment workflow. |

## Publish with GitHub Pages

Upload the contents of this project folder to your repository, preserving the `src`, `docs`, `assets`, and `.github` directories. Set the default branch to `main`, then select **Settings → Pages → Build and deployment → Source → GitHub Actions**. Run **Deploy to GitHub Pages** from the Actions tab, or push a new commit to `main`.

The deployment workflow checks the core tests and stages the four runtime files only. Academic documents, test fixtures, and project notes stay outside the deployed app. A public repository still exposes all committed files, including its documentation. The public report omits the student's number; keep the separate submission report outside the repository.

The resulting URL is supplied by GitHub after deployment. No live project URL is claimed in this package. Detailed instructions, including Git commands and common errors, are in the [Chinese upload guide](docs/github-upload.zh-CN.md). GitHub's [custom workflow documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) explains the deployment permissions and environment.

## Design and research

The original Part 2 document reports interviews with two intended users, represented as P01 and P02. Their requirements motivated the short form, name search and category filters, adjustable warning periods, and explicit backup controls. This repository does not claim a new usability study has been completed.

The [public design report](docs/report/design-report.md) is available in [PDF](docs/report/design-report.pdf). The [validation record](docs/validation-results.md) distinguishes executed checks from remaining work.

The [requirements matrix](docs/requirements.md) maps all fourteen Level 1 requirements and thirteen use cases to interface behavior. [Design system](docs/design-system.md) explains the presentation and interaction decisions. [Usability study protocol](docs/usability-study.md) provides tasks, consent wording, observations, and blank result tables for a future study. [AI assistance](docs/AI-ASSISTANCE.md) records the role of AI in producing this implementation and documentation.

## Data and limitations

Export JSON before clearing browser data, switching devices, or importing a replacement. CSV is for spreadsheet inspection and is not a restore format. The app has no synchronization or encrypted account storage; anyone with access to the same browser profile may be able to read its records. Storage can be blocked or exhausted. The interface reports failed writes instead of claiming a save succeeded. See [Privacy](docs/PRIVACY.md) and [Data model](docs/data-model.md).

## Attribution and contributions

WarrantyMate is an independently implemented coursework prototype. [Warracker](https://github.com/sassanix/warracker) is a related product considered for comparison; its source code is not included here. Bibliographic sources and their use are documented in [References](docs/REFERENCES.md).

Suggestions are welcome through issues and pull requests. Describe the user problem and expected interaction, and follow [Contributing](CONTRIBUTING.md).

## License

Original project code and documentation are provided under the [MIT License](LICENSE), copyright 2026 Zhao Wendi. External works cited in the report retain their own rights.


## Rebuild and review

- [Design gallery](docs/design-gallery.html)
- [Reproduce the report and figures](docs/REPRODUCIBILITY.md)
- [Executed checks and remaining browser verification](docs/validation-results.md)
