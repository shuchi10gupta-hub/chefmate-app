# Implementation plan

## Overview
- **Story/Sub-task:** KAN-16 — Implement recipe search (keyword/ingredient) on recipe list page
- **Goal:** Add a keyword search on the recipe list page so users can filter recipes by title/ingredients. Search must be case-insensitive, partial-match, and bookmarkable via a URL query parameter.
- **Jira:** https://shuchi10gupta.atlassian.net/browse/KAN-16

## Scope
### In scope
- Add a search input on the recipe list page that submits a query parameter (AC-1).
- Filter the recipe query server-side using the query parameter, using case-insensitive partial matching on `title` and `ingredients` columns (AC-1).
- Support empty search (no query param or blank) to return all recipes (AC-2).
- Display a friendly “no recipes found” message when filtered results are empty (AC-3).
- Preserve search term in the URL and reloading retains the filtered view (AC-4).

### Out of scope
- Tokenized/multi-keyword parsing beyond substring matching (ASSUMPTION based on Jira defaults).
- Full-text search / ranking / stemming.
- Schema changes to normalize ingredients.

## Requirements
| AC | Requirement (from story) |
|---|---|
| AC-1 | **Keyword search input**: Given I am on the recipe list page; When I enter a keyword in the search box and submit; Then I see only recipes whose **title or ingredients** contain the keyword (**case-insensitive**, **partial match**). |
| AC-2 | **Empty search shows all recipes**: Given I am on the recipe list page; When the search box is empty and I submit (or I clear the search); Then I see the full recipe list. |
| AC-3 | **No results state**: Given I search for a keyword that matches no recipes; When results are displayed; Then I see a friendly message indicating no recipes were found. |
| AC-4 | **Search is reflected in URL (bookmarkable)**: Given I searched for a keyword; When the results are shown; Then the URL includes a query parameter (e.g., `/?q=chicken`) and reloading preserves the filtered results. |

## Current-state findings (BASE_BRANCH: `main`)
- `EXISTS` `app.py`: Route `/` always runs `SELECT id, title, ingredients, instructions, prep_time_minutes FROM recipes` with no filtering and does not read `request.args`.
- `EXISTS` `templates/index.html`: Renders a table of `recipes` and has no search form/input.
- `EXISTS` `models.py`: SQLite schema defines `recipes(title TEXT, ingredients TEXT, ...)`, confirming the columns referenced by AC-1 exist.
- `UNVERIFIED` Existing automated test framework (no test files reviewed in this run).

## Proposal
### Approach
- Implement a GET-based search using a `q` query parameter on `/` (bookmarkable by design).
- Update `/` handler to:
  - read `q = request.args.get("q", "").strip()`
  - if `q` is empty → run the existing unfiltered query
  - else → run a parameterized `WHERE LOWER(title) LIKE ? OR LOWER(ingredients) LIKE ?` query with `%{q.lower()}%`
- Update `templates/index.html` to include:
  - a small `<form method="get" action="/">` with search input named `q`
  - retain the current query in the input value so users can see/clear it
  - render a “no recipes found” message when `recipes|length == 0`

### Alternatives considered
- SQLite `COLLATE NOCASE` + `LIKE` (simpler SQL): acceptable, but using `LOWER(...)` keeps behavior explicit and portable.
- Adding normalized ingredient table / FTS5: out of scope for this sub-task.

## Milestones
- **M1:** Implement backend filtering on `/` with `q`.
- **M2:** Implement UI search form + empty/no-results states.
- **M3:** Add minimal automated coverage (if test harness exists) and manual verification steps.

## Task checklist
T-01: Add query-parameter-based filtering to the index route
- Description: Update `/` GET handler to read `q` from `request.args` and conditionally apply a parameterized SQL `WHERE` clause that matches `title` or `ingredients` case-insensitively with partial matching.
- Files: `EXISTS app.py`
- AC: AC-1, AC-2, AC-4
- Depends on: none
- Definition of done: Navigating to `/?q=<term>` returns only matching recipes; navigating to `/` or `/?q=` returns all recipes.

T-02: Add search form + URL-preserving UX to the recipe list page
- Description: Add a GET form with input `name="q"` and submit button; ensure the current query is echoed in the input value; provide an obvious way to clear (empty input + submit).
- Files: `EXISTS templates/index.html`
- AC: AC-1, AC-2, AC-4
- Depends on: T-01
- Definition of done: Submitting the form updates the URL to include `q` and reload preserves the filtered list.

T-03: Implement “no recipes found” empty state
- Description: When `recipes` is empty, render a friendly message instead of an empty table body (or alongside the table).
- Files: `EXISTS templates/index.html`
- AC: AC-3
- Depends on: T-01
- Definition of done: Searching for a non-matching term displays the specified message.

T-04: Add tests (or document manual verification if no test harness exists)
- Description: If an automated test setup exists, add tests covering: filter matches title/ingredients, empty query returns all, no-results state, and query persists in response.
- Files: `UNVERIFIED` (determine test framework paths in repo)
- AC: AC-1, AC-2, AC-3, AC-4
- Depends on: T-01, T-02, T-03
- Definition of done: Test suite passes locally/CI; otherwise a documented manual test checklist is added to the PR description and Confluence page.

## Testing and QA
- **Backend behavior (AC-1/2/4):**
  - Validate `/` returns all recipes when `q` missing/blank.
  - Validate `/?q=<term>` filters by title/ingredients (case-insensitive, substring).
- **UI behavior (AC-1/3/4):**
  - Verify search input exists and submits via GET.
  - Verify input retains query value after submit.
  - Verify friendly message shows when results empty.
- **Automated tests:** `UNVERIFIED` until test framework is located.

## Rollout
- Not specified in story.

## Observability and operations
- Not specified in story.

## Risks and mitigations
| Risk | Impact | Mitigation |
|---|---|---|
| Substring search using `LIKE %term%` may be slow with large datasets | Slow page loads | Accept for current scope; consider indexing or FTS in future story. |
| Free-text `ingredients` field yields imperfect matches | User confusion | Document behavior; consider ingredient normalization later. |

## Assumptions
- ASSUMPTION: Search matches `title` and `ingredients` only (description is not included because it’s not required by AC wording).
- ASSUMPTION: Multiple keywords are treated as a single substring (no tokenization).
- ASSUMPTION: SQLite is the only supported DB (per `models.py`).

## Open questions
1) Should the no-results state hide the table entirely or show headers with an empty body?
   - Default: Show a message above the table and keep headers only if results exist.
2) Should search also cover `instructions`?
   - Default: No (not required by AC-1).

## Traceability table
| AC | Tasks | Status |
|---|---|---|
| AC-1 | T-01, T-02 | Covered |
| AC-2 | T-01, T-02 | Covered |
| AC-3 | T-03 | Covered |
| AC-4 | T-01, T-02 | Covered |
