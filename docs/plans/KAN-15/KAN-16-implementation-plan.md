# Overview
- Story: KAN-15 — Chefmate Enhancement (Ingredient Search, Prep-Time Filtering, and Weekly Meal Planner)  
  Jira: https://shuchi10gupta.atlassian.net/browse/KAN-15
- Sub-task: KAN-16 — Implement recipe search (keyword/ingredient) on recipe list page  
  Jira: https://shuchi10gupta.atlassian.net/browse/KAN-16
- Goal: Add a keyword/ingredient search on the recipe list (dashboard) page so users can filter recipes by title or ingredients using a case-insensitive partial match. Search must be bookmarkable via a `q` query parameter and show a friendly “no results” state.

# Scope
## In scope
- Add a keyword search input on the recipe list page that submits to the list route and filters results (AC-1).
- Treat matching as case-insensitive, partial/substring match on recipe title and ingredients text (AC-1).
- When search is empty/cleared, show the full recipe list (AC-2).
- Display a friendly “no recipes found” message when there are zero matches (AC-3).
- Reflect search in URL as `/?q=<term>` and preserve filtered results on reload (AC-4).

## Out of scope
- Multi-term parsing (e.g., `chicken garlic`) beyond simple substring match. (ASSUMPTION)
- Any “dynamic filtering as you type” without submit; not required by KAN-16 ACs (KAN-15 uses word “dynamically” but KAN-16 specifies submit). (ASSUMPTION)
- Ingredient tokenization / structured ingredient model changes. (ASSUMPTION)
- Prep-time filtering, meal planner, shopping list (KAN-15 AC-2..AC-4).

# Requirements
| AC | Requirement (from story) |
|---|---|
| AC-1 | Given I am on the recipe list page; When I enter a keyword in the search box and submit; Then I see only recipes whose title or ingredients contain the keyword (case-insensitive, partial match) |
| AC-2 | Given I am on the recipe list page; When the search box is empty and I submit (or I clear the search); Then I see the full recipe list |
| AC-3 | Given I search for a keyword that matches no recipes; When results are displayed; Then I see a friendly message indicating no recipes were found |
| AC-4 | Given I searched for a keyword; When the results are shown; Then the URL includes a query parameter (e.g., /?q=chicken) and reloading preserves the filtered results |

# Current-state findings
- EXISTS: `app.py` defines `@app.route("/", methods=["GET"])` and fetches all recipes via a fixed SQL query with no filtering: `SELECT id, title, ingredients, instructions, prep_time_minutes FROM recipes`.
- EXISTS: `models.py` defines a SQLite `recipes` table with `title TEXT` and `ingredients TEXT` (free-text), supporting substring matching.
- EXISTS: `templates/index.html` renders the recipe list table but has no search input.
- UNVERIFIED: Any existing automated test setup (no test directory found at repo root tree).

# Proposal
## Approach
- Implement search as a **GET** query parameter `q` on the existing list route (`/`), so results are bookmarkable and reload-safe (matches KAN-16 implementation note).
- In `app.py`, read `q = request.args.get("q", "").strip()`.
- If `q` is non-empty, modify the SQL to filter where `title` or `ingredients` contains the term, case-insensitively.
  - For SQLite, use `LOWER(title) LIKE ? OR LOWER(ingredients) LIKE ?` with parameter `%<lowered q>%` to guarantee case-insensitivity regardless of collation.
- In `templates/index.html`, add a small search form above the table:
  - `<form method="get" action="/">` with an `<input name="q" value="{{ q }}">` to keep the box populated after searching.
  - Include a “Clear” link to `/` (no query params) to satisfy the “clear the search” flow.
- Add a “no results” message when `recipes|length == 0`.

## Alternatives considered
- Rely on `LIKE` case-insensitivity without `LOWER(...)`: simpler but collation-dependent.
- Implement filtering client-side in JS: would not satisfy “bookmarkable via URL” without additional URL synchronization.

# Milestones
- M1: Implement backend query-param filtering and pass search term to template.
- M2: Implement UI search form + no-results state.
- M3: Add tests / QA checklist.

# Task checklist
T-01: Add query-parameter search to recipe list route
- Description: Update the `/` GET route to accept `q` and apply a case-insensitive partial match filter on `title` and `ingredients`, returning all recipes when `q` is empty.
- Files: EXISTS `app.py`
- AC: AC-1, AC-2, AC-4
- Depends on: none
- Definition of done: Manually hitting `/?q=test` returns filtered rows; hitting `/` (or `/?q=`) returns all rows.

T-02: Add search UI, preserve input value, and add clear action
- Description: Add a search form to the recipe list page that submits via GET and keeps the search term populated after submission; provide a clear/reset affordance that removes `q`.
- Files: EXISTS `templates/index.html`; EXISTS `static/style.css` (optional styling)
- AC: AC-1, AC-2, AC-4
- Depends on: T-01
- Definition of done: Submitting the form produces a URL like `/?q=chicken` and the input shows `chicken` after reload; clear action returns to `/`.

T-03: Add friendly “no results” state
- Description: When the filtered recipe list is empty, render a user-friendly message instead of showing a blank table.
- Files: EXISTS `templates/index.html`; EXISTS `static/style.css` (optional styling)
- AC: AC-3
- Depends on: T-02
- Definition of done: Searching for a non-matching term shows the message (and page still renders correctly).

T-04: Add minimal automated tests (or document manual QA if no test harness)
- Description: If a test framework exists/acceptable, add tests that verify query filtering, empty search returns all, and no-results message; otherwise add a lightweight manual QA checklist in the repo docs.
- Files: UNVERIFIED `tests/` (NEW if needed)
- AC: AC-1, AC-2, AC-3, AC-4
- Depends on: T-01, T-03
- Definition of done: `pytest` (or chosen runner) passes; or documented QA steps exist and can be executed consistently.

# Testing and QA
- Unit/integration (preferred):
  - UNVERIFIED/NEW: `tests/test_search.py` using Flask test client to call `/`, `/?q=...` and assert response contains expected recipes / message.
  - AC mapping:
    - AC-1: filtered list contains only matching recipes
    - AC-2: empty `q` returns all seeded recipes
    - AC-3: non-matching `q` returns “no recipes found” message
    - AC-4: response keeps the query value in the rendered input and uses `q` in URL
- Manual QA (backup if no tests):
  - Add 2–3 recipes (one with ingredient “chicken”, one without). Verify filter and clear behavior in browser.

# Rollout
- Not specified in story.

# Observability and operations
- Not specified in story.

# Risks and mitigations
| Risk | Impact | Mitigation |
|---|---|---|
| Free-text ingredients reduce match quality | Users may not find recipes if formatting varies | Document approximate matching; consider structured ingredient model later |
| LIKE %term% performance on large datasets | Slow queries at scale | Accept for current scope; add indexing or full-text search later |
| No existing test harness | Harder to prevent regressions | Add minimal pytest + Flask testing setup or document manual QA |

# Assumptions
- ASSUMPTION: Single substring search term is sufficient for KAN-16.
- ASSUMPTION: Server-side submit-based search is acceptable (no live filtering required).
- ASSUMPTION: No schema change is required; ingredients remain free text.

# Open questions
1. Should search also match instructions/description if present?  
   Default: Only `title` and `ingredients` (per KAN-16 AC wording).
2. Is there an existing testing framework preference (pytest) or should we keep to manual QA?  
   Default: Add pytest + Flask test client if acceptable.

# Traceability table
| AC | Tasks | Status |
|---|---|---|
| AC-1 | T-01, T-02, T-04 | Covered |
| AC-2 | T-01, T-02, T-04 | Covered |
| AC-3 | T-03, T-04 | Covered |
| AC-4 | T-01, T-02, T-04 | Covered |
