# Data model and date rules

## Storage and portability

The application stores one JSON envelope under `warrantymate.v1` in the current origin's `localStorage`. The same envelope format is used for JSON backup. Its format identifier and schema version let the importer reject unrelated or unsupported files.

```json
{
  "format": "warrantymate-backup",
  "schemaVersion": 1,
  "exportedAt": "2026-12-14T08:00:00.000Z",
  "products": []
}
```

The importer accepts at most 2,000 products and a file of at most 5 MiB (5 × 1,024 × 1,024 bytes). These are prototype limits intended to keep validation and browser storage manageable. A browser may refuse storage before those limits are reached.

The timestamp records the envelope/export time. It does not replace the local calendar date used to calculate current statuses. Derived fields such as `expiryDate`, `daysRemaining`, and `status` are recalculated; saved copies of those values would become stale.

## Product fields

| Field | Type | Rule / purpose |
| --- | --- | --- |
| `id` | string | Unique identifier, 1–80 characters; begins with a letter or digit and then uses letters, digits, `_`, or `-`. Import rejects duplicate IDs. |
| `name` | string | Required, trimmed nonempty text, maximum 100 characters. |
| `category` | string | Exactly `Digital devices`, `Home appliances`, `Personal items`, or `Other`. |
| `purchaseDate` | string | Real calendar date in `YYYY-MM-DD`; year at least 1900; no future purchase date. |
| `warrantyMonths` | integer | 1–1200 calendar months. |
| `reminderDays` | integer | 0–3650 days; initial default 7. |
| `brand` | string | Optional, maximum 100 characters; empty string allowed. |
| `channel` | string | Optional purchase channel, maximum 100 characters; empty string allowed. |
| `price` | string | Optional nonnegative amount, at most 999999999 with up to two decimal places; empty string means not recorded. No currency conversion is performed. |
| `notes` | string | Optional plain text, maximum 2000 characters; can contain an after-sales contact. |
| `createdAt` | string | ISO timestamp for record creation. |
| `updatedAt` | string | ISO timestamp for last saved update. |

The interface needs four user-supplied fields. Identifiers and timestamps are generated internally, and the reminder threshold starts at seven days. Optional fields use empty strings in the canonical format. Import normalization may fill absent timestamps and turn accepted numeric strings into canonical integer values; supplied examples include all fields explicitly. Supplied invalid timestamps are rejected. Extra unrecognized product fields are not retained.

## Estimated expiration convention

The prototype adds `warrantyMonths` calendar months to `purchaseDate`. If the same day does not exist in the target month, it uses that month's final day. For example:

| Purchase | Duration | Estimated end date |
| --- | --- | --- |
| 2026-01-31 | 1 month | 2026-02-28 |
| 2024-01-31 | 1 month | 2024-02-29 |
| 2024-02-29 | 12 months | 2025-02-28 |
| 2025-12-14 | 12 months | 2026-12-14 |

This date is treated as the final estimated covered day. A product expiring today has zero remaining days and is labelled **Expiring Soon**, even when its reminder threshold is zero. It becomes **Expired** the following local day. Date-only values are treated as calendar dates so a daylight-saving transition does not add or remove a displayed day.

Let `d` be the difference in calendar days between estimated expiry and the current local date; let `r` be the product's reminder threshold:

| Condition | Status |
| --- | --- |
| `d < 0` | Expired |
| `0 <= d <= r` | Expiring Soon |
| `d > r` | Active |

These are explicit interface semantics. Actual warranty eligibility may use different terms, start dates, exclusions, or inclusive-day conventions. The app retains the word *estimated* to keep that distinction visible.

## Import transaction

1. Read the selected JSON file without changing current records.
2. Parse the envelope and check its format and schema version.
3. Validate all products, dates, numbers, categories, lengths, and unique IDs.
4. Present the incoming record count and the effect on existing data.
5. Await the user's explicit replacement confirmation.
6. Persist the validated replacement; only report success after the storage write succeeds.

An invalid record invalidates the whole import. Cancelled selection or confirmation leaves existing records unchanged. Import replaces the collection; it does not silently merge by name or by ID. Export a backup first when existing records matter.

See [example-backup.json](../data/example-backup.json) for a complete valid file and [invalid-backup.json](../data/invalid-backup.json) for a deliberately invalid date/duration fixture.

## CSV export

CSV is a human-readable tabular export for spreadsheet review. Fields are quoted/escaped where necessary, and potentially executable spreadsheet formula prefixes are neutralized. CSV is not imported by this version; JSON is the supported restore format. The exported status and remaining-day columns are a snapshot at export time; they are not live spreadsheet formulas.

## Storage failure and access

Browser storage can be unavailable, full, cleared, or separate for another URL/profile. A failed write must not be reported as a successful persistent save. Records are not encrypted by the application and are not synchronized. See [Privacy](PRIVACY.md) and the browser's [localStorage documentation](https://developer.mozilla.org/en-US/docs/Web/API/Window/localStorage).
