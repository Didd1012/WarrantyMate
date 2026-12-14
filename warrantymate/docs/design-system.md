# Interface design system

## Design objective

WarrantyMate places the next useful action close to understandable warranty information. It combines a calm inventory view with visible approaching deadlines, a short entry form, and explicit control over destructive actions. These choices respond to the P2 requirements; their usability benefits are design hypotheses until tested with intended users.

The main interface is in English to match the course report. Repository setup and submission instructions are also provided in Chinese. Exact runtime styles are defined in `styles.css`; the report snapshots document the intended arrangement and states.

## Information hierarchy and routes

| Area | Primary question answered | Primary action |
| --- | --- | --- |
| Dashboard | “What needs my attention?” | Open an approaching deadline or add a product. |
| My Products | “Where is the record I need?” | Search/filter and open details. |
| Add Product | “What information is enough to save?” | Complete four required fields and save. |
| Warranty Details | “What is covered until when?” | Read dates, adjust a reminder, or edit. |
| Backup & Restore | “How do I keep or move a copy?” | Export JSON or review an import. |
| Design previews | “What could a later interaction look like?” | Inspect clearly labelled examples. |

Desktop navigation uses a consistent sidebar. Narrow layouts reflow the content and keep navigation and actions accessible without relying on hover. Product details are a focused view rather than an overloaded row of editable fields.

## Visual roles

| Role | Treatment | Reason |
| --- | --- | --- |
| Background | Warm near-white surface | Keeps dense information readable without visual clutter. |
| Main text and navigation | Dark navy | Separates headings and labels from secondary guidance. |
| Primary action | Teal | Gives Save/Add and important navigation a consistent visual identity. |
| Approaching expiry | Amber surface with a text label | Draws attention without relying on color recognition. |
| Expired / destructive | Red treatment with explicit words | Separates past deadlines and irreversible actions. |
| Active | Calm positive treatment with “Active” text | Confirms current state without competing with warnings. |
| Secondary text | Muted dark neutral | Keeps dates, helper copy, and metadata subordinate but readable. |
| Focus | Visible outline | Helps keyboard users track the active control. |

An icon supports, but never replaces, the product name, status, or action label. The status vocabulary is consistent across Dashboard, products, details, and date preview. The application includes its own simple visual elements and does not require remote icon or font services.

## Forms and feedback

The default form asks for name, category, purchase date, and warranty months. Additional details are collapsed into a secondary area so a new user can finish with the minimum information. A calculated-date preview responds to valid input. It is labelled as an estimate and does not require the user to re-enter a derived date.

Validation identifies the affected field and preserves other entered values. Invalid input should explain how to fix it: “Enter a positive number of months” is more useful than a generic failure code. Saving is reported only after persistence succeeds. A failed save needs a visible message because a reassuring success state would produce the wrong mental model.

Search, category, status, and sort controls operate together. A no-results state tells the user that the filter combination found nothing and offers recovery; it does not imply that saved data has disappeared. A truly empty collection offers a route to add the first product and an explicit demonstration-data action.

## Destructive and replacement actions

Delete names the affected record and gives a clear cancel route. The initial safe path is cancellation. Import validates the whole file first, shows the effect of replacement, and awaits explicit confirmation. Cancellation leaves records unchanged. Export is available before replacement so a user can keep a copy.

Dialogs should keep keyboard focus inside while open, support an appropriate escape/cancel action, and restore focus to a meaningful location. Browser verification must check these behaviors; a static image cannot demonstrate them.

## Accessible interaction targets

The design aims for readable text, reflow, visible focus, semantic labels, keyboard operation, and status meaning independent of color. Review normal text against a 4.5:1 contrast target and large text against 3:1. Interactive boundaries and focus cues also need appropriate contrast. Prefer generous touch targets, around 44 CSS pixels where practical; this is a project usability target, not a claim that every control has been audited.

Check reading and focus order after responsive reflow. Give decorative icons no redundant accessible name. Announce important results or failures in a way that does not unexpectedly move focus. Accessible labels should name actions in the same words shown on screen.

These targets draw on [WCAG 2.2](https://www.w3.org/TR/2024/REC-WCAG22-20241212/). The project does not claim full WCAG conformance; automated checks, static contrast review, keyboard checks, and assistive-technology testing cover different risks.

## Alternative concepts

The report compares the chosen task-oriented layout with a table-first workspace and a multi-step registration wizard. A table exposes many fields at once but can make narrow-screen reading and early attention more difficult. A wizard divides entry into steps but increases navigation for a task requiring only four fields. These are reasoned tradeoffs, not reported experimental results. Their snapshots are preserved with the design report so future evaluation can challenge the decisions.

## Verification boundaries

See [Validation results](validation-results.md) for checks actually executed in this package. A design snapshot establishes layout and content evidence; it does not show that a browser interaction or assistive technology worked. The [Testing guide](TESTING.md) describes remaining browser acceptance tasks, and the [study protocol](usability-study.md) describes participant evaluation.
