# KAN-11 implementation plan

## Overview

**Story:** KAN-11 — Implement recipe search matching title OR ingredients (server-side filtering)  
**Parent:** KAN-10 — Chefmate Enhancement (Ingredient Search, Prep-Time Filtering, and Weekly Meal Planner)  
**Jira:** https://shuchi10gupta.atlassian.net/browse/KAN-11

**Goal:** Add server-side recipe filtering driven by a search term so the recipe list returns only recipes whose **title** or **ingredients** contain the term (OR match). This sub-task explicitly delivers backend support (query param), with UI entry handled by a separate gap.

## Scope

### In scope

- Backend filtering in `/` route using an incoming search term (via query param `q`). (AC-1)
- OR match across `recipes.title` and `recipes.ingredients`, using a parameterized query. (AC-1)

### Out of scope

- Search bar UI / client-side dynamic behavior (GAP-01 dependency). (From sub-task description)
- Prep-time filtering/sorting. (KAN-10 AC-2)
- Meal planner calendar and shopping list. (KAN-10 AC-3, AC-4)

## Requirements

| AC | Requirement (from story) |
|---|---|
| AC-1 | Given the user is on the main recipe dashboard viewing all saved recipes, When the user enters a keyword or ingredient name into the search bar (e.g., "chicken", "garlic", or "pasta"), Then the recipe list dynamically filters and displays only records where the title or ingredients list contains the search term. |

## Current-state findings (repo `main`)

- **EXISTS**: `app.py` `index()` currently selects all recipes with no WHERE clause: `SELECT id, title, ingredients, instructions, prep_time_minutes FROM recipes`. (Path: `app.py`)
- **EXISTS**: SQLite connection helper returns `sqlite3.Row` and uses parameterized queries elsewhere (insert/delete). (Path: `models.py`, `app.py`)
- **EXISTS**: Main list template renders recipes but has no search term wiring/echo. (Path: `templates/index.html`)

## Proposal

- Add optional query parameter `q` to `/`.
- When `q` is blank/missing: return all recipes (existing behavior).
- When `q` is provided: run a parameterized SQLite query with OR condition: `WHERE title LIKE ? COLLATE NOCASE OR ingredients LIKE ? COLLATE NOCASE` and bind `%q%` to both parameters.
- Pass `q` back to the template for later UI integration (even if not used yet), to support preserving state when GAP-01 adds a search input.

**Alternatives considered**

- Use `LOWER(title) LIKE LOWER(?)`: more verbose and may prevent index usage; unnecessary given SQLite supports `COLLATE NOCASE`.
- Client-side filtering: not aligned with the current server-rendered architecture and would still require backend support for large lists.

## Milestones

- M1: Implement backend query-param filtering (app route + SQL)
- M2: Add automated tests for OR matching and non-inclusion

## Task checklist

T-01: Add query-param driven OR filtering in index route
- Description: Update `GET /` to read `q` from query params and conditionally add a parameterized WHERE clause that matches `title` OR `ingredients` (case-insensitive). Preserve existing behavior when `q` is empty.
- Files: `app.py` (EXISTS)
- AC: AC-1
- Depends on: none
- Definition of done: Hitting `/?q=chicken` returns only rows where `title` or `ingredients` contains "chicken" (case-insensitive); hitting `/` returns all rows.

T-02: Add automated tests for OR search behavior
- Description: Add tests that seed a temporary database with recipes covering: title-only match, ingredients-only match, and no match; assert that each scenario returns the correct set when calling `GET /?q=...`.
- Files: `tests/test_search.py` (NEW), `conftest.py` or existing test harness (UNVERIFIED)
- AC: AC-1
- Depends on: T-01
- Definition of done: Test suite passes; tests prove (1) title-only match included, (2) ingredients-only match included, (3) unrelated recipes excluded, and (4) empty query returns all.

## Testing and QA

- **Automated**: Add HTTP-level Flask tests for `GET /` with and without `q` to validate filtering semantics. (AC-1)
- **Manual**: Run the app locally, add a few recipes, then browse to `/?q=<term>` and confirm the table shows only expected rows. (AC-1)

**Test expectations** (minimum)

- Searching term that exists only in title includes that recipe.
- Searching term that exists only in ingredients includes that recipe.
- Searching term that exists in neither excludes that recipe.
- Empty/missing `q` returns the unfiltered list.

## Rollout

Not specified in story. Proposed: deploy as part of the normal Flask app release; no data migration needed.

## Observability and operations

Not specified in story/repo. No logging changes planned for this sub-task.

## Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Search semantics differ from user expectations (free-form ingredients text; substring search only) | False positives/negatives | Document substring behavior; keep scope limited to AC-1; consider tokenization only if later required. |
| Performance degrades with large recipe counts (LIKE full scan) | Slow list rendering | Accept for small dataset; if needed later add indexes and/or FTS, but out of scope here. |

## Assumptions

- **ASSUMPTION:** Case-insensitive matching is desired; implement via SQLite `COLLATE NOCASE`.
- **ASSUMPTION:** Multi-word input is treated as a single substring (no tokenization).
- **ASSUMPTION:** “Dynamic filtering” is satisfied via server-rendered GET reload for this app.
- **ASSUMPTION:** The repo has (or will add) a Python test harness (pytest/Flask test client). Current test setup is UNVERIFIED and may require follow-up ticket if missing.

## Open questions

1) Should whitespace-only `q` behave the same as missing `q`?
- Default: Treat as empty and return all recipes.

2) Should matching be case-insensitive across all environments?
- Default: Yes, using `COLLATE NOCASE`.

## Traceability table

| AC | Tasks | Status |
|---|---|---|
| AC-1 | T-01, T-02 | Covered |
