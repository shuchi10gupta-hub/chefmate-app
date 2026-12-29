# Overview
- Story: KAN-14 — Chefmate Enhancement (Ingredient Search, Prep-Time Filtering, and Weekly Meal Planner)  
  Jira: https://shuchi10gupta.atlassian.net/browse/KAN-14
- Sub-task: KAN-17 — Implement ingredient/keyword search on main recipe dashboard (AC-1)  
  Jira: https://shuchi10gupta.atlassian.net/browse/KAN-17
- Goal: Add a search bar on the main recipe dashboard to filter recipes by title or ingredients using a case-insensitive substring match. Clearing the search returns all recipes; a friendly empty-state message is shown when no matches are found.

# Scope
## In scope
- Backend supports `q` query parameter (e.g., `/?q=chicken`) for recipe list filtering (AC-1).
- Filter matches against recipe `title` OR `ingredients` using case-insensitive, partial match (AC-1).
- Clearing / empty search term returns to showing all recipes (AC-2).
- UI shows an empty-state message when no matches (AC-3).
- Use parameter binding for SQL (non-functional constraint).

## Out of scope
- Prep-time sorting/filtering (KAN-14 AC-2).
- Meal planner calendar (KAN-14 AC-3).
- Grocery list generation (KAN-14 AC-4).
- Structured ingredients schema/tokenization beyond free-text substring match. (ASSUMPTION)
- “As-you-type” dynamic filtering via JS; default is submit-based GET form unless clarified. (ASSUMPTION)

# Requirements
| AC | Requirement (from story) |
|---|---|
| AC-1 | Given the user is on the main recipe dashboard viewing saved recipes, when the user enters a keyword/ingredient into a search bar and submits/changes the value, then only recipes whose title or ingredients contain the term (case-insensitive) are displayed. |
| AC-2 | Given the search term is empty, when the user clears the search input, then the dashboard returns to showing all recipes. |
| AC-3 | Given no recipes match the search term, when the user searches, then the UI displays an empty-state message (e.g., “No recipes match your search”). |

# Current-state findings
- EXISTS: `app.py` route `@app.route("/", methods=["GET"])` currently returns **all** recipes and does not read a query parameter.
- EXISTS: `models.py` stores `title` and `ingredients` as free-text columns in SQLite, enabling substring search.
- EXISTS: `templates/index.html` displays the recipe list but has no search form or empty-state message.
- EXISTS: `templates/add_recipe.html` exists but is unrelated to listing/search.
- UNVERIFIED: Any automated test harness (no `tests/` in repo root tree on `main`).

# Proposal
## Approach
- Implement server-side filtering on the existing list endpoint (`/`) using a `q` query parameter.
  - Read: `q = request.args.get("q", "").strip()`.
  - If non-empty, execute a parameterized SQL query with a case-insensitive substring match:
    - `WHERE LOWER(title) LIKE ? OR LOWER(ingredients) LIKE ?`
    - params: `f"%{q.lower()}%"` for both placeholders.
  - Else, run existing query (show all recipes).
- Pass `q` into the template (`render_template("index.html", recipes=recipes, q=q)`), so the input remains populated.
- Add a GET form to `templates/index.html` that submits `q` and provides a clear link back to `/`.
- Add an empty-state message when `recipes` is empty (either always, or only when `q` is non-empty—needs confirmation).
- Ensure SQL uses parameter binding (constraint) and never string concatenation.

## Alternatives considered
- Rely on SQLite `LIKE` being case-insensitive by default: simpler, but collation-dependent; `LOWER(...)` is more explicit.
- Client-side filtering with JS: not aligned with “use query param q” guidance and won’t scale; also harder to keep URL in sync.

# Milestones
- M1: Backend query parameter + SQL filtering.
- M2: UI search bar + clear behavior + empty-state.
- M3: Tests (or documented manual QA) validating ACs.

# Task checklist
T-01: Add query-parameter search to recipe dashboard route
- Description: Update `/` GET route to read `q` and filter recipes by `title` or `ingredients` using a case-insensitive substring match with parameter binding.
- Files: EXISTS `app.py`
- AC: AC-1, AC-2
- Depends on: none
- Definition of done: `/?q=<term>` returns only matching rows; `/` and `/?q=` return all rows; no SQL string concatenation.

T-02: Add search bar UI and clear/reset affordance
- Description: Add a GET search form to `templates/index.html` that submits `q` and keeps the input value after searching; add a clear link/button that navigates to `/`.
- Files: EXISTS `templates/index.html`; EXISTS `static/style.css` (optional)
- AC: AC-1, AC-2
- Depends on: T-01
- Definition of done: Submitting search navigates to `/?q=...` and the input shows the current `q`; clear returns to unfiltered list.

T-03: Add empty-state message for no matches
- Description: Render a friendly message when `recipes` is empty after a search.
- Files: EXISTS `templates/index.html`; EXISTS `static/style.css` (optional)
- AC: AC-3
- Depends on: T-02
- Definition of done: Searching for a non-matching term renders “No recipes match your search” (or final agreed copy).

T-04: Add automated tests (preferred) or manual QA checklist
- Description: If adding pytest is acceptable, add a minimal Flask test client suite validating filtering, clear behavior, and empty-state. Otherwise, document repeatable manual QA steps.
- Files: NEW `tests/test_recipe_search.py` (preferred); UNVERIFIED `requirements.txt` update needed if pytest not present
- AC: AC-1, AC-2, AC-3
- Depends on: T-01, T-03
- Definition of done: Tests pass in CI/local, or manual QA checklist is documented and verified.

# Testing and QA
- Automated (preferred):
  - NEW: `tests/test_recipe_search.py`
  - Create test DB rows (or use a temp sqlite DB) and assert:
    - AC-1: `/?q=chicken` includes chicken recipe and excludes others
    - AC-2: `/?q=` behaves like `/` (all recipes)
    - AC-3: `/?q=nonexistent` includes empty-state message
- Manual QA (backup):
  1. Add 2 recipes: one with ingredient “chicken”, one without.
  2. Search “chicken” -> only matching recipe shows.
  3. Clear search -> both recipes show.
  4. Search “zzzz” -> empty-state message shows.

# Rollout
- Not specified in story.

# Observability and operations
- Not specified in story.

# Risks and mitigations
| Risk | Impact | Mitigation |
|---|---|---|
| Free-text ingredients limit match quality | Some recipes may not be found due to formatting | Keep substring match per AC; revisit structured ingredients later |
| `LIKE %term%` performance on larger datasets | Slower list load | Accept for current scope; consider indexing/FTS later |
| No test harness currently | Regressions possible | Add minimal pytest + Flask test client or document manual QA |

# Assumptions
- ASSUMPTION: Ingredients are treated as plain text; substring search is acceptable.
- ASSUMPTION: Submit-based filtering via GET form is acceptable for “submits/changes the value”.

# Open questions
1. Should “dynamic filters” mean as-you-type (JS) or is submit-based acceptable?  
   Default: Submit-based GET search form.
2. Should empty-state message show only after a search, or also when there are no recipes at all?  
   Default: Show message when `q` is non-empty and results are empty.

# Traceability table
| AC | Tasks | Status |
|---|---|---|
| AC-1 | T-01, T-02, T-04 | Covered |
| AC-2 | T-01, T-02, T-04 | Covered |
| AC-3 | T-03, T-04 | Covered |
