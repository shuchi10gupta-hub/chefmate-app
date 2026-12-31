# Overview
- **Story**: KAN-22 — Chefmate Enhancement (Ingredient Search, Prep-Time Filtering, and Weekly Meal Planner)
- **Sub-task**: KAN-23 — Implement prep-time sorting controls on Recipe Dashboard (Shortest ↔ Longest)
- **Goal**: Add a user-selectable prep-time sort option on the main recipe dashboard and apply it server-side so the list is correctly ordered by `prep_time_minutes`. Ensure the selected sort persists via URL parameters.
- **Jira**: 
  - Story: https://shuchi10gupta.atlassian.net/browse/KAN-22
  - Sub-task: https://shuchi10gupta.atlassian.net/browse/KAN-23

# Scope
## In scope
- Add a prep-time sorting control (Shortest→Longest and Longest→Shortest) to the main recipe dashboard UI. (KAN-22 **AC-2**, KAN-23 AC)
- Support sorting via a query parameter on `GET /` and apply SQL `ORDER BY` based on selection. (KAN-22 **AC-2**, KAN-23 AC)
- Persist selection via URL querystring so refresh/share retains sort. (KAN-23 AC-3)
- Define consistent behavior for missing/invalid `prep_time_minutes` values (default documented). (KAN-23 AC-1/2)

## Out of scope
- Ingredient search bar and dynamic keyword filtering. (KAN-22 **AC-1**)
- Prep-time “Quick Meals Under 30 Mins” filtering (duration threshold filters). (KAN-22 **AC-2** other options)
- Weekly meal planner calendar and grocery list generation. (KAN-22 **AC-3**, **AC-4**)
- Database migration/cleanup of existing `prep_time_minutes` values unless required to meet numeric sorting. (ASSUMPTION)

# Requirements
| AC | Requirement (from story) |
|---|---|
| AC-2 | Given the user is viewing the recipe list, When the user selects a prep-time filter or sorting option (e.g., Quick Meals Under 30 Mins, Prep Time: Shortest to Longest, or Prep Time: Longest to Shortest), Then the recipe items are correctly re-ordered or filtered according to the selected duration criteria. |

> Note: KAN-23 additionally specifies sorting ASC/DESC and persisting via URL querystring; those are treated as sub-task requirements.

# Current-state findings (main)
- `EXISTS` `app.py`: `index()` uses `SELECT ... FROM recipes` with **no** `ORDER BY` and does not read query params. (`app.py`)
- `EXISTS` `templates/index.html`: recipe list is a static table with no sort controls. (`templates/index.html`)
- `UNVERIFIED` DB schema type for `recipes.prep_time_minutes` (numeric vs text) is not confirmed in repo files reviewed here; inserts are done with raw form string. (`app.py`)

# Proposal
Implement server-side sorting controlled by a querystring parameter on `GET /`:
- `?sort=prep_time_asc` → `ORDER BY CAST(prep_time_minutes AS INTEGER) ASC` (with handling for missing/invalid)
- `?sort=prep_time_desc` → `ORDER BY CAST(prep_time_minutes AS INTEGER) DESC`

Add a small UI control (e.g., `<select name="sort">`) above the table that submits on change (or via a “Sort” button) and sets the `sort` query param.

**Reasoning**
- Server-side ordering keeps implementation simple (no JS needed) and works with larger datasets.
- Querystring persistence satisfies KAN-23 requirement to retain state across refresh/share.

**Alternatives considered**
- Client-side sorting with JS: rejected because current UI has no JS and would not persist via shareable URL without additional work.
- Sorting in Python after fetch: possible, but SQL `ORDER BY` is simpler and avoids pulling all rows to sort in memory.

# Milestones
- **M1**: Add backend support for sort param and correct ordering.
- **M2**: Add UI control + persist selection.
- **M3**: Add/execute tests or manual QA checklist.

# Task checklist
T-01: Add `sort` query parameter handling to recipe index route
- Description: Read `request.args.get("sort")` in `index()` and choose an allowed ORDER BY clause for prep-time sorting.
- Files: `EXISTS app.py`
- AC: AC-2
- Depends on: none
- Definition of done: Visiting `/` with `?sort=prep_time_asc` and `?sort=prep_time_desc` returns recipes in expected order.

T-02: Implement numeric-safe ORDER BY for `prep_time_minutes` with missing/invalid handling
- Description: Use SQLite expressions to sort by numeric prep time while pushing missing/invalid values to the bottom.
- Files: `EXISTS app.py`
- AC: AC-2
- Depends on: T-01
- Definition of done: For a dataset including blank/non-numeric `prep_time_minutes`, those rows appear last for both ASC and DESC sorts.

T-03: Add dashboard UI control for prep-time sorting and persist selection
- Description: Add a sort dropdown (or links) in `templates/index.html` that sets `sort` query param and reflects current selection.
- Files: `EXISTS templates/index.html`
- AC: AC-2
- Depends on: T-01
- Definition of done: User can select “Prep Time: Shortest to Longest” / “Longest to Shortest” and the URL includes `sort=...` and stays applied on refresh.

T-04: Add lightweight verification (manual QA checklist or automated test if test harness exists)
- Description: Document repeatable QA steps; if a test framework exists, add a small route-level test that asserts ordering.
- Files: `NEW docs/plans/KAN-22/KAN-23-implementation-plan.md` (QA section references); `UNVERIFIED` (tests folder)
- AC: AC-2
- Depends on: T-01, T-03
- Definition of done: QA steps executed and captured in plan; if tests are added, they pass.

# Testing and QA
- **Manual QA (required)**
  - Start app locally.
  - Create at least 4 recipes with prep times: `5`, `30`, `120`, and blank/invalid (if UI allows).
  - Verify `/` default ordering unchanged (unless a default sort is chosen).
  - Verify `/?sort=prep_time_asc` orders: 5 → 30 → 120 → (blank/invalid last).
  - Verify `/?sort=prep_time_desc` orders: 120 → 30 → 5 → (blank/invalid last).
  - Verify changing the dropdown updates the URL and persists after refresh.
- **Automated tests**: UNVERIFIED (no test harness confirmed in repo). If present, add a small test that uses Flask test client to request both sort modes and assert order.

# Rollout
Not specified in story. (This is a small UI+backend change; deploy with normal release process.)

# Observability and operations
Not specified in story.

# Risks and mitigations
| Risk | Impact | Mitigation |
|---|---|---|
| `prep_time_minutes` stored as TEXT / contains non-numeric strings | Incorrect ordering (lexicographic) or unstable casting | Use `CAST(prep_time_minutes AS INTEGER)` and explicit “invalid last” ordering expression; document expected behavior. |
| Unclear default sort behavior when `sort` param absent | UX inconsistency | Keep current behavior (no enforced ordering) unless product decides a default; document in open questions. |

# Assumptions
- ASSUMPTION: It is acceptable to implement sorting without JavaScript (full page reload on selection).
- ASSUMPTION: It is acceptable to keep current default ordering when no sort parameter is provided.

# Open questions
1. Should there be a default sort when the user first visits `/`?
   - Default: No default sort; only apply ordering when `sort` is set.
2. Should “Quick Meals Under 30 Mins” be included in this sub-task?
   - Default: No; sorting only (per selected gap / KAN-23 scope).
3. What is the canonical DB type for `prep_time_minutes`?
   - Default: Treat as potentially text; cast safely in query.

# Traceability table
| AC | Tasks | Status |
|---|---|---|
| AC-2 | T-01, T-02, T-03, T-04 | Covered |
