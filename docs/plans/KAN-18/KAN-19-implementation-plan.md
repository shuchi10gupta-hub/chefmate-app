# Overview
- Story: KAN-18 — Chefmate Enhancement (Ingredient Search, Prep-Time Filtering, and Weekly Meal Planner)
- Sub-task: KAN-19 — Add ingredient/keyword search with dynamic filtering on Recipes list
- Goal: Add a search bar on the main recipe dashboard and implement server-side filtering so the recipe list shows only recipes whose title or ingredients contain the user-entered search term.
- Jira (story): https://shuchi10gupta.atlassian.net/browse/KAN-18
- Jira (sub-task): https://shuchi10gupta.atlassian.net/browse/KAN-19

# Scope
## In scope
- Add a search input on the main recipe dashboard (AC-1).
- Accept a search term from the dashboard and filter recipes where `title` or `ingredients` contains the term (AC-1).
- Preserve existing behavior when search is empty (AC-1).
- Show an empty-state message when there are no matching recipes (ASSUMPTION; not explicitly stated in AC-1).

## Out of scope
- Prep-time sorting/filtering options (AC-2; handled by a different sub-task).
- Meal Planner tab and weekly calendar view (AC-3).
- Generate Shopping List behavior (AC-4).
- Advanced search features (tokenization, AND/OR operators, fuzzy matching) (ASSUMPTION).

# Requirements
| AC | Requirement (from story) |
|---|---|
| AC-1 | Given the user is on the main recipe dashboard viewing all saved recipes, When the user enters a keyword or ingredient name into the search bar (e.g., "chicken", "garlic", or "pasta"), Then the recipe list dynamically filters and displays only records where the title or ingredients list contains the search term. |

# Current-state findings
- EXISTS: `app.py` defines route `/` that returns all recipes with `SELECT id, title, ingredients, instructions, prep_time_minutes FROM recipes` and no `WHERE` clause (no filtering).
- EXISTS: `templates/index.html` renders a table of `recipes` and has no search input.
- UNVERIFIED: Where the SQLite schema for `recipes` is defined (imported `models.init_db()` in `app.py`, but not inspected in this plan).

# Proposal
Implement **server-side filtering via a `q` query parameter** on the existing `/` route, and a simple search form in `templates/index.html` that submits via GET.

Reasons:
- Minimizes moving parts (no new API endpoint required).
- Keeps “dynamic filters” interpretation compatible with the story wording while remaining simple: user enters search term and the list updates on submit (or potentially on input with progressive enhancement later).
- Works with current server-rendered templates.

Alternatives considered:
- Client-side filtering: would require all recipes to be loaded and filtered in JS; not ideal as data grows.
- AJAX live search endpoint: better UX but adds complexity not required by the story; can be added later.

# Milestones
- M1: Add UI search form to dashboard template.
- M2: Add backend query parameter handling and SQL filtering.
- M3: Add test coverage (or minimal QA steps if no test framework exists).

# Task checklist
T-01: Add search UI to recipe dashboard
- Description: Add a search bar (GET form) to `templates/index.html` that submits the search term as `q` and preserves the input value on reload.
- Files: EXISTS `templates/index.html`
- AC: AC-1
- Depends on: none
- Definition of done: Dashboard renders a search input; submitting performs a GET request containing `q=<term>`.

T-02: Implement server-side filtering in index route
- Description: Read `q` from `request.args`, and when non-empty, run a parameterized SQL query filtering on `title` OR `ingredients` with `LIKE` and case-insensitive matching where supported.
- Files: EXISTS `app.py`
- AC: AC-1
- Depends on: T-01
- Definition of done: With `q` provided, only matching recipes are returned to the template; with empty `q`, all recipes return.

T-03: Add empty state for no matches
- Description: If the filtered result set is empty, show a clear “no results” message on the dashboard.
- Files: EXISTS `templates/index.html`
- AC: AC-1
- Depends on: T-02
- Definition of done: Searching for a non-matching term shows an empty state message instead of an empty table (or alongside it).

T-04: Add basic verification coverage
- Description: Add minimal automated checks if a test framework exists; otherwise document manual QA steps in the PR and ensure behavior is verified locally.
- Files: UNVERIFIED (tests folder not confirmed); potentially NEW `tests/test_search.py` (only if test framework exists)
- AC: AC-1
- Depends on: T-02
- Definition of done: Evidence that AC-1 is verified (automated test passing or documented manual steps executed).

# Testing and QA
- Automated tests: UNVERIFIED (no test framework confirmed in repo). If present, add/extend tests to cover:
  - AC-1 search matches title
  - AC-1 search matches ingredients
  - AC-1 empty query returns all recipes
- Manual QA (if no tests):
  1. Create two recipes: one with title containing “pasta”, one with ingredients containing “garlic”.
  2. Search `pasta` → only title match appears.
  3. Search `garlic` → ingredient match appears.
  4. Clear search → full list appears.

# Rollout
Not specified in story.

# Observability and operations
Not specified in story.

# Risks and mitigations
| Risk | Impact | Mitigation |
|---|---|---|
| SQLite case-sensitivity differs by collation and environment | Search may miss matches | Use `LOWER(column) LIKE LOWER(?)` pattern if needed; confirm behavior in local QA. |
| Ingredient data is free-text | Partial matches may be inconsistent | Keep matching simple and document limitations; consider structured ingredients later. |

# Assumptions
- ASSUMPTION: “Dynamically filters” can be satisfied by server-side filtering on form submit (not necessarily live as-you-type updates).
- ASSUMPTION: Displaying a “No results found” empty state is acceptable UX though not explicitly stated.

# Open questions
1. Should “dynamic filtering” mean live as-you-type, or submit-to-filter is acceptable?
   - Default: Submit-to-filter via GET form.
2. Should matching be case-insensitive?
   - Default: Yes (implement case-insensitive matching).
3. Multi-word search semantics (AND vs OR)?
   - Default: Treat the full input as one substring.

# Traceability table
| AC | Tasks | Status |
|---|---|---|
| AC-1 | T-01, T-02, T-03, T-04 | Covered |
