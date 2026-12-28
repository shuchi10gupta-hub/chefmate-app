# KAN-9 Implementation Plan

**Jira:** https://shuchi10gupta.atlassian.net/browse/KAN-9

## Overview
**Story:** KAN-9 — Add ingredient/keyword search to recipe dashboard (filter by title or ingredients)

**Goal:** Add a submit-based search box to the main recipe dashboard that filters recipes by a case-insensitive substring match against either recipe title or ingredients. When the search is empty, the dashboard continues to show all recipes; when no matches exist, show a friendly empty-state message.

## Scope
### In scope
- Search UI on recipe dashboard using a GET form and querystring (e.g., `/?q=garlic`). (AC1.1–AC1.4)
- Backend filtering in `/` route that matches search term against both `title` and `ingredients`, case-insensitive. (AC1.1, AC1.2)
- Empty search returns all recipes. (AC1.3)
- Empty-state message when no recipes match. (AC1.4)
- Persist the entered search term in the input after rendering results. (ASSUMPTION; aligns with sub-task “Assumptions / Decisions”)

### Out of scope
- “Dynamic”/live filtering without form submit (JavaScript). (ASSUMPTION; story default is submit-based)
- Prep-time sorting/filtering (KAN-8 AC-2)
- Meal planner (KAN-8 AC-3)
- Shopping list generation (KAN-8 AC-4)
- Ingredient normalization / separate ingredients table

## Requirements
| AC | Requirement (from story) |
|---|---|
| AC1.1 | Given the user is on the main recipe dashboard When the user enters a search term and submits Then only recipes whose title contains the term (case-insensitive) are displayed. |
| AC1.2 | Given the user is on the main recipe dashboard When the user enters a search term and submits Then only recipes whose ingredients contain the term (case-insensitive) are displayed. |
| AC1.3 | Given the user clears the search term (empty string) When the dashboard refreshes Then all recipes are displayed. |
| AC1.4 | Given there are no matches for the search term When the user searches Then the UI shows an empty state message (e.g., “No recipes match your search.”) and does not error. |

## Current-state findings
- **EXISTS:** Main dashboard route `index()` is `GET /` and currently fetches all recipes with no filtering: `app.py`.
- **EXISTS:** Dashboard template has no search UI and always renders the recipes table: `templates/index.html`.
- **EXISTS:** SQLite connection helper provides `sqlite3.Row` rows and a single `recipes` table: `models.py`.
- **NEW:** No automated tests exist in repository (not found/verified in this run). Any tests added will be new files. (UNVERIFIED: repo-wide test tooling not inspected beyond key files)

## Proposal
### Approach
- **Server-rendered GET search form** on `/` using query parameter `q`. Reason: simplest change, bookmarkable URLs, no JS required; aligns with sub-task defaults.
- **Case-insensitive substring match** implemented in SQLite query using `COLLATE NOCASE` with `LIKE`, e.g., `title LIKE ? COLLATE NOCASE OR ingredients LIKE ? COLLATE NOCASE`. Reason: explicit behavior across environments and avoids relying on SQLite build options; keeps query readable.
- **Empty query**: treat missing/blank/whitespace-only `q` as “no filtering” and return all rows. Reason: directly satisfies AC1.3.
- **No results**: render a message above or below the table area when `recipes` is empty and a search term was provided. Reason: satisfies AC1.4 without errors.

### Alternatives considered
- **Use `LOWER(column) LIKE LOWER(?)`**: acceptable; choose `COLLATE NOCASE` for readability and less function-wrapping on columns.
- **Client-side filtering**: not chosen; requires JS and loading all recipes first (scales worse) and conflicts with submit-based assumption.

## Milestones
- **M1:** Add search parameter handling and SQL filtering in backend
- **M2:** Add search form + empty state in UI
- **M3:** Add tests and verification steps

## Task checklist
### T-01: Add query parameter parsing and filtering SQL to dashboard route
- Description: Update `index()` to read `q` from `request.args`, normalize it (strip whitespace), and conditionally execute a filtered query against `title` or `ingredients` using a case-insensitive `LIKE`.
- Files: EXISTS `app.py`
- AC: AC1.1, AC1.2, AC1.3
- Depends on: none
- Definition of done: Manual run: navigating to `/?q=<term>` filters results; `/?q=` or no `q` shows all recipes; no SQL errors occur.

### T-02: Add search UI (GET form) and persist query value
- Description: Add a search form to `templates/index.html` that submits to `/` via GET with field name `q`. Pass `q` back to the template and pre-fill the input value to persist the term after searching.
- Files: EXISTS `templates/index.html`, EXISTS `app.py`
- AC: AC1.1, AC1.2, AC1.3
- Depends on: T-01
- Definition of done: UI displays a search box; submitted searches reload page with `?q=...`; search term remains visible in the input after results render.

### T-03: Add empty-state message for no matches
- Description: Render a message when `recipes` is empty after a non-empty search term is submitted (e.g., “No recipes match your search.”). Ensure page still renders without table errors.
- Files: EXISTS `templates/index.html`, EXISTS `app.py`
- AC: AC1.4
- Depends on: T-02
- Definition of done: Searching for an unmatched term renders an empty state message and no server/template errors occur.

### T-04: Add minimal test coverage for search behavior
- Description: Add Flask route tests covering title match, ingredients match, empty query returns all, and no matches message. Use Flask test client and a temporary SQLite db file (or monkeypatch `models.DB_PATH`) to avoid mutating developer data.
- Files: NEW `tests/test_search.py` (name may vary based on existing conventions; none verified), EXISTS `app.py`, EXISTS `models.py`
- AC: AC1.1, AC1.2, AC1.3, AC1.4
- Depends on: T-01, T-02, T-03
- Definition of done: Tests pass locally and assert filtered content present/absent in response HTML; no matches asserts empty-state message appears.

## Testing and QA
### Automated
- **Route/template tests (recommended):** NEW `tests/test_search.py`
  - AC1.1: create recipes “Garlic Bread” and “Pasta”; GET `/?q=garlic` asserts “Garlic Bread” present and “Pasta” absent.
  - AC1.2: create recipe with ingredients containing “garlic”; GET `/?q=garlic` asserts it appears.
  - AC1.3: GET `/` and GET `/?q=` assert all seeded recipes appear.
  - AC1.4: GET `/?q=doesnotexist` asserts empty-state message appears.

### Manual smoke tests
- From dashboard, search using mixed case (e.g., `GaRlIc`) and confirm matches are case-insensitive.
- Search with leading/trailing spaces (e.g., `%20garlic%20`) and confirm trimming behaves as expected. (ASSUMPTION: trimming whitespace)

## Rollout
Not specified in story. Suggested: deploy as normal; change is backward-compatible and only affects dashboard listing behavior.

## Observability and operations
Not specified in story / repo. No additional logging required.

## Risks and mitigations
| Risk | Impact | Mitigation |
|---|---|---|
| SQLite case-sensitivity differences for `LIKE` | Search results may differ across environments | Use explicit `COLLATE NOCASE` in query and cover with tests |
| Free-text ingredients lead to partial/false matches | User sees unexpected matches | Accept as current behavior; document as future enhancement (normalization) |
| Test setup may conflict with current DB path usage | Tests could write to `db/chefmate.db` | Use temp DB and monkeypatch `models.DB_PATH` / inject connection; ensure cleanup |

## Assumptions
- **ASSUMPTION:** Search is submit-based (GET form), not live filtering.
- **ASSUMPTION:** Substring match is acceptable (wildcards around the term).
- **ASSUMPTION:** Whitespace-only queries are treated as empty.
- **ASSUMPTION:** The search input should retain its value after the results are rendered.

## Open questions
1. Should “dynamic filtering” in KAN-8 AC-1 be interpreted as live filtering (JS) or submit-based?
   - Default: submit-based GET search, per KAN-9 description.
2. Should the no-match empty state replace the table entirely, or show an empty table plus message?
   - Default: show message and either hide table body or show empty body (implementation choice).
3. Do we need to escape/normalize special characters in `q` beyond parameterization?
   - Default: rely on SQL parameter binding and no extra escaping.

## Traceability table
| AC | Tasks | Status |
|---|---|---|
| AC1.1 | T-01, T-02, T-04 | Covered |
| AC1.2 | T-01, T-02, T-04 | Covered |
| AC1.3 | T-01, T-02, T-04 | Covered |
| AC1.4 | T-03, T-04 | Covered |
