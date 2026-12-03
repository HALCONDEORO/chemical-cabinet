# Changelog

## Unreleased

- Disposal log: `/log.csv` downloads every retirement record (name, date, reason and method, newest first) as a UTF-8 CSV with the same formula precautions as the inventory export, linked from the Disposal log page. It is a report, not an importable backup.

- Uploads: `python -m chemical_cabinet.orphans --data /absolute/path` lists uploaded files that no product refers to, and referenced files that are missing. It is read-only (nothing is deleted or moved) and reports files younger than an hour as recent, not as orphans, because an upload may still be waiting for its database row. Simultaneous edits of the same product can leave unreferenced uploads; they only use disk space.
- Search: typing without accents now finds accented text (`lejia` finds `Lejía`). Case and accent marks are ignored in the name, location and notes; the order of results and the exact location filter do not change.

- CSV import: `python -m chemical_cabinet.csv_import` reads a CSV file into the cabinet. It previews by default and writes only with `--apply`; the whole file is checked first and nothing is imported if any row is invalid; see docs/CSV-IMPORT.md for the columns, the demo file and the limits.

- Easier local start: `python -m chemical_cabinet.launcher` (or `start` in the portable file built by `python tools/build_zipapp.py`) serves on localhost only, uses a stable data folder in your home directory unless you pass an absolute `--data`, opens your browser after the port is bound (`--no-browser` to skip) and refuses a busy port. Standard library only; the portable file holds no data. Python must still be installed. Exercised on Linux with Python 3.10 only; see docs/LOCAL-INSTALL.md.

- Add and edit: when a field is not valid, the form comes back with what you typed and a message that names the field, instead of a bare error page. A chosen photo or data sheet is not kept; choose it again.
- MCP: new read-only `inventory_summary` tool for AI agents. It returns full counts (active, flagged, expired, expiring soon, invalid or missing dates) and points to review for record details, with no product names, notes or file paths by default and no 500-row truncation.

- Uploads: a photo or data sheet is now written to a new file that cannot replace an existing one, and a failed write removes only the partial file it created, so a name collision can no longer overwrite or delete another product's sheet. Serving `/files/` refuses a symlinked or non-regular upload folder and does not follow a symlink as the last path part (checked on POSIX; this is not a defence against a local user who can change the folders).

- Docs: a user guide (docs/USER-GUIDE.md), troubleshooting (docs/TROUBLESHOOTING.md), synthetic demo records (docs/examples/demo-records.json) with a test that checks them, and a clearer MCP guide.

- Cabinet page: filter by exact location, sort by expiry, location, name or newest, and the printed review sheet keeps the same filters. The list is now read with one SQL query per page (search, filter, sort and paging in the database), with indexes on active products and on the disposal log. Dates that are not ISO (for example `2030-06` or text) are flagged "invalid expiry date" and kept as typed; nothing is converted or rewritten. Speed numbers in the project notes come from synthetic data, not real use.

- Cabinet page: each product is an article with its own heading; the Edit, Safety data sheet and Retire controls get names that include the product name; the skip link moves focus to the main content. Checked once in headless Chrome and with structural tests; not tested with screen readers, and not a WCAG audit.

- MCP server: refuses to start on a data folder with a `RESTORE_INCOMPLETE` marker or a missing or dangling database path, opens only an existing database and never creates the schema, turns storage errors into tool errors instead of ending the session, rejects item ids outside the SQLite integer range, and turns SQLite foreign keys on for its connections. Stop the web app and MCP before restoring a backup; there is no lock against concurrent use.

- CSV export: cells that start with a formula character after spaces, line breaks or a byte order mark are now prefixed with an apostrophe too. The original text is kept. This is a conservative defence, not a promise for every spreadsheet program. See docs/EXPORTING.md.

- Backups: archives and restored folders are private to the owner (zip 0600, folders 0700, files 0600). Backup creation refuses a source folder that still has the `RESTORE_INCOMPLETE` marker, including a dangling symlink. The size limit now counts the manifest, so verify and restore accept a backup at exactly the limit. Backup creation also checks that the core inventory tables and columns exist; this is a structural check only, not a check that the inventory is sound. No encryption and no locking against concurrent use.

## 0.1.1 - 2026-11-15

- Editing a product from a search, filter or page now returns to that same view after saving, and the edit page has a "Back to the list" link.
- The cabinet page shows 100 products per page with Previous/Next links that keep the search, filter and sort; it says which range is shown.
- The backup command prints one clear `error:` line and exits with status 1 when it refuses something (for example restoring onto a folder that exists), instead of a Python traceback.
- Filter checkboxes and the Clear link now have 44px touch targets.
- Tests that read every page's HTML for keyboard basics: skip link first, no positive tabindex, one h1, language set, every control and image named. It does not drive a real browser.
- Project site: new captures (filters, current form borders) and text for search, backups and editing.
- MCP read tools take optional `limit` and `offset`; a second text block says when more records remain. Pages are not a snapshot (see docs/AI-AGENTS.md).
- Form field borders are darker so the boundary of each field reaches 3:1 contrast (WCAG 1.4.11), with a test.
- MCP server: malformed tool parameters (non-object params, non-string name, non-object arguments) now get a JSON-RPC -32602 error instead of ending the session.
- Search, "needs attention" filter and soonest-expiry sort on the cabinet page.
- Offline backups: `python -m chemical_cabinet.backup create|verify|restore`. Restore goes to a new folder and leaves a `RESTORE_INCOMPLETE` marker until done; the app refuses to start on a folder that still has it.
- Edit a product (name, place, quantity, dates; new photo or sheet replaces the old one only if given).
- Uploads: a failed save no longer leaves orphan files, and replacing a photo or sheet deletes the old file.
- Retiring a product is now atomic: a concurrent double retire no longer writes two log rows, and a failed log write rolls the retirement back.
- CSV export (`/export.csv`) and a printable review sheet (`/review`).
- Form fields have labels; pages have a main landmark, a named navigation and a skip link.
- Test that starts the real MCP server process and talks to it over stdio.

## 0.1.0

- Inventory with photo, safety data sheet, dates and review flags.
- Retire products with a reason and disposal method; disposal log.
- Host, Origin and form-token checks; upload type and size limits.
- Optional local MCP server for AI assistants, read-only by default.
- Project page in `docs/`.
