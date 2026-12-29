# Overview
- **Story**: KAN-20 — Chefmate Enhancement (Ingredient Search, Prep-Time Filtering, and Weekly Meal Planner)  
  Jira: https://shuchi10gupta.atlassian.net/browse/KAN-20
- **Sub-task**: KAN-21 — Add ingredient/keyword search to recipe dashboard (title + ingredients)  
  Jira: https://shuchi10gupta.atlassian.net/browse/KAN-21
- **Goal**: Add a keyword/ingredient search input on the main recipe dashboard and filter recipes by matching the search term against recipe title or ingredients. Filtering must be partial/substring, case-insensitive, and use parameterized SQL.

# Scope
## In scope
- **AC-1.1** (KAN-21 DoD #1): Add search bar to the recipe dashboard and filter recipes where `title` or `ingredients` contains the search term.
- **AC-1.2** (KAN-21 DoD #2): Provide a clear/reset path to return to the full unfiltered list.
- **AC-1.3** (KAN-21 DoD #3): Case-insensitive matching.
- **AC-1.4** (KAN-21 DoD #4): Empty-state UI when no recipes match.
- **NFR**: Use parameterized SQL queries.

## Out of scope
- Client-side “live as you type” filtering without refresh (**ASSUMPTION**: server-side filtering via `GET /?q=` is acceptable).
- Tokenized multi-keyword search, ranking, fuzzy matching (**ASSUMPTION**).
- Filtering by prep time (KAN-20 AC-2).
- Meal planner + grocery list generation (KAN-20 AC-3, AC-4).

# Requirements
| AC | Requirement (from story / sub-task) |
|---|---|
| AC-1 | Given the user is on the main recipe dashboard viewing all saved recipes, When the user enters a keyword or ingredient name into the search bar (e.g., "chicken", "garlic", or "pasta"), Then the recipe list dynamically filters and displays only records where the title or ingredients list contains the search term. |
| KAN-21-DoD-1 | Given the user is on the main recipe dashboard viewing all saved recipes, when the user enters a keyword/ingredient into the search bar and submits, then only recipes whose title or ingredients contain the search term are displayed. |
| KAN-21-DoD-2 | Given the user has an active search term, when the user clears the search bar and submits (or clicks “Clear”), then the full unfiltered list of recipes is displayed. |
| KAN-21-DoD-3 | Given recipes exist that differ only in letter casing (e.g., “Garlic” vs “garlic”), when the user searches for “garlic”, then matching is case-insensitive and returns both. |
| KAN-21-DoD-4 | Given the user searches for a term that matches no recipe title or ingredients, when results are shown, then the UI displays an empty-state message (e.g., “No recipes match your search.”). |

# Current-state findings
- **EXISTS**: `app.py` defines `GET /` route `index()` which currently returns *all* recipes with `SELECT id, title, ingredients, instructions, prep_time_minutes FROM recipes` (no `WHERE`, no query params). (`app.py`)
- **EXISTS**: `templates/index.html` renders the dashboard with an “Add a recipe” link and a table of recipes; there is currently no search `<form>` or `<input>`. (`templates/index.html`)
- **UNVERIFIED**: DB collation/case-sensitivity behavior for SQLite `LIKE` in this app runtime (depends on SQLite build and PRAGMA settings). We will implement case-insensitive behavior explicitly in SQL to avoid relying on defaults.

# Proposal
## Approach
- Implement server-side filtering via query string `GET /?q=<term>`.
  - Reason: simplest change consistent with the current server-rendered Flask app and the story wording (“search bar”).
- Update `index()` in `app.py` to conditionally add a `WHERE` clause when `q` is present.
  - Use parameterized query with placeholders.
  - Implement case-insensitive search with `LOWER(title) LIKE LOWER(?) OR LOWER(ingredients) LIKE LOWER(?)`.
- Update `templates/index.html`:
  - Add a search form (`method="get"`, `action="/"`) with input `name="q"`.
  - Preserve the entered query value (so the user sees what they searched).
  - Add a “Clear” link back to `/`.
  - Show an empty-state message when `recipes|length == 0`.

## Alternatives considered
- Client-side filtering of already-loaded recipes (JS): rejected because the current table renders server-side and would still require loading all recipes; also adds JS complexity not required by Jira.
- Full-text search (SQLite FTS): rejected as overkill for the current dataset and not required by AC.

# Milestones
- **M1**: Backend query-parameter handling + safe SQL filtering.
- **M2**: Dashboard UI (search + clear + empty state).
- **M3**: Add basic automated tests (if test harness exists) or document manual test steps.

# Task checklist
T-01: Add query param handling + parameterized search SQL in index route
- Description: Read `q` from `request.args`, and when present execute a parameterized SQL query filtering by title/ingredients using substring match and explicit case-insensitive comparison.
- Files: `app.py` (EXISTS)
- AC: AC-1, KAN-21-DoD-1, KAN-21-DoD-3
- Depends on: none
- Definition of done: Visiting `/` returns full list; visiting `/?q=<term>` returns only matching recipes; query is parameterized (no string concatenation).

T-02: Add search UI (form + clear link) to dashboard
- Description: Add a GET form with `input name="q"` and a clear link back to `/`; preserve query in input value.
- Files: `templates/index.html` (EXISTS)
- AC: AC-1, KAN-21-DoD-1, KAN-21-DoD-2
- Depends on: T-01
- Definition of done: Search input appears on dashboard; submitting the form appends `q` to the URL; clear returns to unfiltered list.

T-03: Add empty-state UI when no recipes match
- Description: When the filtered `recipes` list is empty, display a user-friendly message instead of an empty table (or above it).
- Files: `templates/index.html` (EXISTS)
- AC: KAN-21-DoD-4
- Depends on: T-02
- Definition of done: Searching for a non-matching term shows “No recipes match your search.” (or equivalent) in the UI.

T-04: Add lightweight test coverage or documented manual QA steps for search
- Description: Prefer automated tests if a test framework exists; otherwise add explicit manual verification steps to validate filtering, clear behavior, and case-insensitivity.
- Files: `tests/test_search.py` (NEW) **OR** `README.md` (EXISTS) **UNVERIFIED** (only if tests are not present)
- AC: AC-1, KAN-21-DoD-1, KAN-21-DoD-2, KAN-21-DoD-3, KAN-21-DoD-4
- Depends on: T-01, T-02, T-03
- Definition of done: Either (a) automated tests pass in CI/local, or (b) manual QA checklist is added and followed with evidence in Jira.

# Testing and QA
## Automated (preferred; UNVERIFIED until repo is checked for tests)
- Add/extend Flask route tests to verify:
  - `GET /` returns all recipes (baseline).
  - `GET /?q=garlic` returns only matches by title/ingredients.
  - Search is case-insensitive (`garlic` matches stored `Garlic`).
  - `GET /?q=nomatch` shows empty-state message.

## Manual QA (fallback)
- Create 2 recipes with ingredients containing `Garlic` and `garlic` in different cases.
- Verify `/ ?q=garlic` returns both.
- Verify “Clear” returns full list.
- Verify non-matching query shows empty-state message.

**Test expectations for PR**: Plan-only PR (no code changes). When implementing, expect either unit/integration tests to pass (if present) or manual QA checklist to be executed.

# Rollout
Not specified in story.

# Observability and operations
Not specified in story.

# Risks and mitigations
| Risk | Impact | Mitigation |
|---|---|---|
| Case-insensitive search behavior differs across SQLite environments | Users see inconsistent results | Use explicit `LOWER(...) LIKE LOWER(?)` rather than relying on SQLite default `LIKE` behavior. |
| Large recipe table + substring search causes slow queries | Poor UX | Acceptable for small datasets; if needed later, add indexes/FTS as follow-up. |

# Assumptions
- **ASSUMPTION**: “Dynamically filters” is satisfied via server-side filtering on submit (page refresh) using `GET /?q=`.
- **ASSUMPTION**: Substring matching is acceptable (not whole-word only).

# Open questions
1. Should the filter update without submitting (live filtering)?
   - Default: No; use submit-based server-side filtering.
2. Should empty-state hide the table entirely vs show an empty table plus message?
   - Default: show the message and either hide the table body or keep headers.
3. Should search apply to instructions as well?
   - Default: No; only title + ingredients per AC.

# Traceability table
| AC | Tasks | Status |
|---|---|---|
| AC-1 | T-01, T-02, T-04 | Covered |
| KAN-21-DoD-1 | T-01, T-02, T-04 | Covered |
| KAN-21-DoD-2 | T-02, T-04 | Covered |
| KAN-21-DoD-3 | T-01, T-04 | Covered |
| KAN-21-DoD-4 | T-03, T-04 | Covered |
