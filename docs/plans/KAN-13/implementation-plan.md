# Overview
- Story: **KAN-13** — Add ingredient/keyword search on recipe dashboard (filters by title/ingredients) — AC-1
- Goal: Implement a search capability on the main recipe dashboard so users can filter recipes by a term that matches recipe **title** or **ingredients**. Search must be case-insensitive and support partial substring matches.
- Jira: https://shuchi10gupta.atlassian.net/browse/KAN-13

# Scope
## In scope
- **AC-1** Add a search input on the recipe dashboard and filter results to recipes whose title or ingredients contain the search term.
- **AC-2** Clearing the search term returns the full list of recipes.
- **AC-3** Empty state message when no recipes match.
- **NFR-1** Case-insensitive matching.
- **NFR-2** Partial substring matching.

## Out of scope
- ASSUMPTION: Structured ingredient parsing (ingredients are free text per story).
- ASSUMPTION: Advanced search operators (AND/OR, quoted phrases) not stated in story.
- ASSUMPTION: Pagination/sorting changes.

# Requirements
| AC | Requirement (from story) |
|---|---|
| AC-1 | Given the user is on the recipe dashboard, when they enter a search term (keyword or ingredient) and submit (or type), then only recipes whose title or ingredients contain the term are displayed. |
| AC-2 | Given an active search term, when the user clears the search term, then the full recipe list is displayed again. |
| AC-3 | Given no recipes match the search term, when the search is applied, then the UI shows an empty state message (e.g., “No recipes found”). |
| NFR-1 | Search should be case-insensitive. |
| NFR-2 | Search should support partial substring matches (e.g., SQL LIKE). |

# Current-state findings
- EXISTS: `app.py` defines `index()` at route `/` and currently fetches all recipes via `SELECT id, title, ingredients, instructions, prep_time_minutes FROM recipes` with no filtering.
- EXISTS: `templates/index.html` renders a static table of recipes and contains no search UI.
- UNVERIFIED: Test framework presence (no `tests/` directory checked in this plan yet); repository root listing shows only app and templates.

# Proposal
## Default approach (per story notes)
- Implement **server-side** filtering using a GET query parameter (e.g., `/?q=chicken`).
  - Reason: aligns with story “Report default: server-side GET param”, requires minimal JS, keeps results shareable via URL.
- Use SQL `LIKE` with `LOWER(...)` on both column and query to achieve **case-insensitive substring matching**.
  - Reason: matches NFRs; ingredients are stored as free text.

## Alternatives considered
- Client-side JavaScript filtering on the already-rendered table.
  - Rejected by default because the story explicitly calls out server-side default and current backend already queries DB.

# Milestones
- M1: Confirm UX details (submit vs type) and implement backend filtering.
- M2: Add UI search controls + empty state behavior.
- M3: Add automated tests (if test harness exists) and smoke test.

# Task checklist
T-01: Add server-side search filtering to index route
- Description: Extend `/` route to read a search term from a GET query parameter (name TBD; default `q`) and filter recipes by title or ingredients using case-insensitive substring match.
- Files: EXISTS `app.py`
- AC: AC-1, AC-2, NFR-1, NFR-2
- Depends on: none
- Definition of done: With `/?q=<term>`, backend returns only matching rows; with no `q` (or blank) returns all rows.

T-02: Add search UI controls to recipe dashboard
- Description: Add a search input to `templates/index.html` that submits via GET to `/` and preserves the current search term in the input value.
- Files: EXISTS `templates/index.html`
- AC: AC-1, AC-2
- Depends on: T-01
- Definition of done: User can enter term and submit to see filtered list; clearing input and submitting shows all recipes.

T-03: Add empty-state message when no matches
- Description: Update dashboard template to display an explicit empty state message (e.g., “No recipes found”) when recipes list is empty under an active search.
- Files: EXISTS `templates/index.html`
- AC: AC-3
- Depends on: T-02
- Definition of done: When `recipes` is empty and `q` is non-empty, page shows empty state message.

T-04: Add/adjust automated tests for search behavior
- Description: Add tests for filtering logic and empty state rendering (AC-1/2/3) if a test harness exists; otherwise, document a manual QA checklist and create a minimal harness as a follow-up question.
- Files: UNVERIFIED `tests/` (may be NEW)
- AC: AC-1, AC-2, AC-3, NFR-1, NFR-2
- Depends on: T-01, T-02, T-03
- Definition of done: Automated tests pass in CI/local run OR (if no framework exists) manual checklist executed and recorded (requires confirmation).

# Testing and QA
## Automated
- UNVERIFIED: If using `pytest`, add:
  - NEW `tests/test_search.py`: tests index route filters by title/ingredients, case-insensitive substring.
  - NEW `tests/test_index_template.py`: tests empty state message appears when no results and query present.

## Manual smoke tests
- AC-1/NFRs: Add recipes with known titles/ingredients; search by partial substring and different casing; verify only matches shown.
- AC-2: Clear search term and submit; verify full list returns.
- AC-3: Search for non-existent term; verify “No recipes found” message.

# Rollout
- Not specified in story.

# Observability and operations
- Not specified in story.

# Risks and mitigations
| Risk | Impact | Mitigation |
|---|---|---|
| Ingredients are free-text so matching is substring-based | Potential false positives/negatives | Align with NFR (LIKE substring) and document behavior in UI/help text if needed (requires requirement confirmation). |
| SQL query performance degrades with LIKE on large datasets | Slow dashboard load | Keep scope minimal; consider indexing or full-text search as future work (out of scope). |
| Unclear UX: submit vs live typing | Rework risk | Confirm expected trigger (submit button vs oninput) before UI finalization. |

# Assumptions
- ASSUMPTION: Query parameter name is `q` (story provides example `/?q=...`).
- ASSUMPTION: Search is triggered by form submit (not live-as-you-type) unless confirmed.
- ASSUMPTION: Empty state should only show when an active search is present (not when DB has no recipes at all).

# Open questions
1) Should search trigger on submit only, or live as the user types?
- Default: submit via GET form (no JS).

2) Should the search term be trimmed (leading/trailing whitespace) before applying?
- Default: yes, trim and treat blank as “no search”.

3) What exact empty state copy should be used?
- Default: “No recipes found”.

4) Is there an existing test framework requirement (pytest/unittest) for this repo?
- Default: add pytest only if already present; otherwise keep manual QA and raise a follow-up task.

# Traceability table
| AC | Tasks | Status |
|---|---|---|
| AC-1 | T-01, T-02 | Covered |
| AC-2 | T-01, T-02 | Covered |
| AC-3 | T-03 | Covered |
| NFR-1 | T-01, T-04 | Covered |
| NFR-2 | T-01, T-04 | Covered |
