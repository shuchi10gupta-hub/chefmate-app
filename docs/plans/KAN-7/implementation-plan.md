# KAN-7 implementation plan

## Overview
- **Sub-task:** KAN-7 — Implement Weekly Meal Planner page (Mon–Sun) with breakfast/lunch/dinner slots
- **Parent story:** KAN-5 — Chefmate Enhancement (Ingredient Search, Prep-Time Filtering, and Weekly Meal Planner)
- **Goal:** Add a Meal Planner page reachable from the main recipe dashboard that renders a Monday–Sunday weekly grid with breakfast/lunch/dinner slots and supports assigning an existing saved recipe to each slot so the chosen recipe is displayed in the corresponding cell. Persistence across refresh/sessions is explicitly out of scope for this sub-task.
- **Jira:** https://shuchi10gupta.atlassian.net/browse/KAN-7

## Scope
### In scope
- Navigation entry (“Meal Planner”) accessible from the main recipe dashboard. (AC-1)
- Meal Planner page that renders a weekly grid (Mon–Sun) with 3 slots/day (breakfast/lunch/dinner). (AC-1)
- Assign an existing saved recipe to a selected day + meal slot (in-session). (AC-2)
- Display assigned recipes in the correct grid cells. (AC-2, AC-3)

### Out of scope
- Persistence / DB schema changes for meal plan assignments. (From sub-task “Out of scope”; see Assumptions/Open questions)
- Grocery list generation. (Sub-task out of scope)
- Ingredient search and prep-time filtering. (Sub-task out of scope)
- Multi-week navigation, date picking, or true calendar widgets. **ASSUMPTION** based on “Calendar view interpreted as a simple weekly grid/table unless clarified otherwise.”

## Requirements
| AC | Requirement (from story) |
|---|---|
| AC-1 | Weekly grid present: Given the user is on the main recipe dashboard, When the user navigates to the Meal Planner tab/page, Then the system displays a weekly grid for Monday through Sunday with breakfast/lunch/dinner slots. |
| AC-2 | Assign recipe to a slot: Given the user is viewing the weekly meal planner, When the user selects a day and meal slot and chooses a recipe from their saved recipes, Then the chosen recipe is shown in that slot in the weekly schedule. |
| AC-3 | Assigned recipes visible on view: Given the user has assigned recipes to one or more slots, When the weekly planner is displayed, Then all assigned recipes are visible in the corresponding day/meal cells. |

## Current-state findings
- **EXISTS:** Flask app routes for index, add recipe (GET/POST), delete recipe (POST) in `app.py`.
- **EXISTS:** Main recipe dashboard template at `templates/index.html` includes only an “Add a recipe” link and a recipes table; no Meal Planner nav exists yet.
- **EXISTS:** Recipes are loaded from SQLite via `SELECT id, title, ingredients, instructions, prep_time_minutes FROM recipes` in `app.py`.
- **UNVERIFIED:** Whether the app uses Flask sessions/secret key configuration suitable for storing in-session meal plan assignments (no config present in `app.py` beyond `app = Flask(__name__)`).
- **NEW:** Meal Planner route handler(s) and template(s): e.g., `/meal-planner` endpoint and `templates/meal_planner.html`.

## Proposal
### Approach
- Add a new route `GET /meal-planner` to render the weekly grid and provide the list of saved recipes for selection. This is the smallest change aligned with existing server-rendered templates.
- Add a new route `POST /meal-planner/assign` to accept `day`, `meal`, and `recipe_id` and update an in-memory/in-session structure, then redirect back to `/meal-planner`. This satisfies “assign then show” without DB changes (out of scope).
- Store assignments in Flask session (preferred) keyed by day+meal (e.g., `{"mon.breakfast": 3}`). If session is not available/configured, fallback to a module-level global dict as a temporary solution (explicitly not safe for multi-user; see Risks).
- On `GET /meal-planner`, resolve assigned `recipe_id` values to recipe titles by reading from SQLite (existing recipe storage). Render the grid with resolved titles in cells.
- Add a “Meal Planner” navigation link on `templates/index.html` pointing to `/meal-planner`.

### Alternatives considered
- Persist meal plan in a new DB table (rejected: explicitly out of scope).
- Single endpoint with GET/POST on `/meal-planner` (possible; two endpoints keeps responsibilities clearer and simplifies testing/redirect patterns).
- Client-side-only planner using browser localStorage (not chosen; requirement and current app are server-rendered, and behavior would differ across devices/browsers; also not specified).

## Milestones
- M1: Add route(s) + template for weekly grid rendering (AC-1)
- M2: Add assignment flow + display assigned recipes in grid (AC-2, AC-3)
- M3: Add tests and basic styling adjustments (AC-1..3)

## Task checklist
**T-01: Add Meal Planner navigation entry from dashboard**
- Description: Add a “Meal Planner” link on the main recipe dashboard template that routes to the planner page.
- Files: `templates/index.html` (EXISTS)
- AC: AC-1
- Depends on: none
- Definition of done: Manual check: dashboard renders a visible “Meal Planner” link that navigates to planner page without 404.

**T-02: Implement Meal Planner page route and weekly grid rendering**
- Description: Add `GET /meal-planner` route that fetches saved recipes and renders a weekly grid (Mon–Sun x breakfast/lunch/dinner).
- Files: `app.py` (EXISTS), `templates/meal_planner.html` (NEW)
- AC: AC-1
- Depends on: T-01
- Definition of done: Visiting `/meal-planner` returns 200 and shows 7 days and 3 meal slots per day.

**T-03: Implement assignment POST endpoint (day + meal slot + recipe)**
- Description: Add `POST /meal-planner/assign` to accept form fields for day, meal, and recipe_id; update in-session assignment mapping; redirect to `/meal-planner`.
- Files: `app.py` (EXISTS)
- AC: AC-2
- Depends on: T-02
- Definition of done: Submitting assignment form results in redirect to planner and selected slot shows chosen recipe.

**T-04: Render assigned recipes in corresponding grid cells**
- Description: Update planner template to show assigned recipe titles in each day/meal cell by resolving stored recipe IDs to titles on page load.
- Files: `app.py` (EXISTS), `templates/meal_planner.html` (NEW)
- AC: AC-2, AC-3
- Depends on: T-03
- Definition of done: After assigning multiple slots, refreshing `/meal-planner` shows all assigned recipes in correct cells (within same session, per out-of-scope persistence constraint).

**T-05: Add basic automated tests for planner rendering and assignment**
- Description: Add tests using Flask test client to verify: planner page renders grid; posting assignment results in visible assigned recipe in response. Keep tests aligned with current repository test setup (if none exists, add minimal pytest harness).
- Files: `requirements.txt` (EXISTS, update if needed), `test_meal_planner.py` (NEW) **UNVERIFIED path convention**
- AC: AC-1, AC-2, AC-3
- Depends on: T-02, T-03, T-04
- Definition of done: Tests pass in CI/local (e.g., `pytest`) and validate at least one assignment appears in correct slot.

## Testing and QA
- Unit/integration (Flask test client):
  - Test 1: `GET /meal-planner` returns 200 and includes all 7 day labels and 3 meal labels. (AC-1) (File: `test_meal_planner.py` NEW; path UNVERIFIED)
  - Test 2: Seed DB with a recipe, POST `/meal-planner/assign` with day/meal/recipe_id, follow redirect, assert recipe title appears in expected cell marker. (AC-2, AC-3)
- Manual QA checklist:
  - From `/`, click “Meal Planner” → planner grid renders. (AC-1)
  - Assign recipe to Monday breakfast; verify it appears. (AC-2)
  - Assign multiple slots; verify all are visible on view. (AC-3)

## Rollout
Not specified in story.

## Observability and operations
Not specified in story. (No logging/metrics requirements stated.)

## Risks and mitigations
| Risk | Impact | Mitigation |
|---|---|---|
| Flask session is not configured (no `SECRET_KEY`), blocking use of session storage. | Cannot reliably store assignments even within a browser session. | Add `app.config["SECRET_KEY"]` with env override; if not allowed, use module-level dict as fallback and document limitation. |
| Module-level in-memory assignments are not multi-user safe and reset on process restart. | Unexpected cross-user leakage or lost assignments. | Prefer session-based storage; highlight as limitation consistent with out-of-scope persistence; propose follow-up ticket for DB persistence (GAP-04) if needed. |
| Ambiguity in “calendar view” expectations. | UI mismatch with stakeholder expectations. | Clarify with product; default to HTML table grid (Mon–Sun columns or rows) with labeled meal slots. |

## Assumptions
- **ASSUMPTION:** “Calendar view” means a simple weekly grid/table; no date picker or multi-week scrolling is required.
- **ASSUMPTION:** One recipe per slot; selecting again replaces the previous assignment (as hinted in Jira open questions).
- **ASSUMPTION:** In-session persistence (within same browser session) is acceptable; cross-session persistence remains out of scope.
- **ASSUMPTION:** Test framework is either absent or minimal; adding pytest is acceptable if required by T-05 (needs verification in repo).

## Open questions
- Should assignments persist across refresh/sessions?
  - Default: No; store in-session only (or in-memory) per out-of-scope note.
- Confirm “one recipe per slot” behavior (replace vs allow multiple).
  - Default: Replace existing assignment for the selected day+meal.
- Should the grid layout be days as columns vs rows?
  - Default: Days as columns with meal rows (Breakfast/Lunch/Dinner) for readability.
- Do we need a way to clear an assignment (set slot to empty)?
  - Default: Not required unless requested; can be added by selecting a “None” option if easy.

## Traceability table
| AC | Tasks | Status |
|---|---|---|
| AC-1 | T-01, T-02, T-05 | Covered |
| AC-2 | T-03, T-04, T-05 | Covered |
| AC-3 | T-04, T-05 | Covered |
