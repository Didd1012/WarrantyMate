# Privacy and data handling

This document describes the supplied WarrantyMate prototype. It is a practical description of the implementation, not a claim that every possible hosting or browser environment has the same policies.

## What the app stores

Product names, categories, purchase dates, warranty durations, reminder thresholds, optional brand/channel/price/notes, record IDs, and creation/update timestamps are stored in the current browser's `localStorage` under `warrantymate.v1`. The user decides what optional text to enter. The app does not require an invoice, product photograph, email address, account, or identity document.

## Where the data goes

The runtime has no analytics integration or remote data API. Add, edit, search, filter, and calculation operations run in the browser. JSON import reads a local file selected by the user. JSON and CSV export create local downloads. The application does not upload the product collection as part of those operations.

When hosted online, the hosting provider still receives normal requests for the application's HTML, CSS, and JavaScript and may handle connection logs under its own policies. Publishing a website is distinct from sending its locally entered product records to a server. See the hosting provider's own privacy information when deploying.

## Local access and persistence

Storage belongs to an origin and browser profile. Changing scheme, hostname, port, browser profile, or device can lead to a different collection. Clearing site data removes it; private browsing may discard it when that session ends. Browsers can restrict storage or refuse a write. The app reports storage failures, but cannot restore data that no longer exists without a backup. MDN documents these browser constraints for [localStorage](https://developer.mozilla.org/en-US/docs/Web/API/Window/localStorage).

The app does not implement login or encryption. Someone who can use the same browser profile, or code running with that origin's privileges, may be able to access its stored records. Use notes for information you are comfortable keeping in that context.

## Backups

JSON backups can contain every field you entered. Keep downloaded files in an appropriate personal location and share only the records you intend to disclose. CSV is for viewing in a spreadsheet; JSON is needed for restore. Import asks for confirmation because it replaces the current collection.

The repository's `data/` examples and screenshots are fictional. They are suitable for demonstrations; real invoice images and interview recordings are not part of the public repository.

## Deleting records

Delete individual records through their detail pages and confirm the action. To remove the entire stored collection using browser controls, clear this site's storage. If you need the records later, export a JSON backup first. Removing local data does not delete copies already downloaded as backups.

## Future features

Email notifications, OCR, and cross-device synchronization are not included. Adding any of them would change the data flow and require updated documentation and explicit user choices before information is sent to a service.
