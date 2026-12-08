# Chefmate

A minimal Flask + SQLite web app to store and manage recipes. This is an intentionally-limited baseline for future enhancement work.

## Features

- List all recipes on the homepage
- Add a recipe
- Delete a recipe

## Database

Single SQLite table: `recipes`  with columns:

- `id` (PK autoincrement)
- `title` (text)
- `ingredients` (text)
- `instructions` (text)
- `prep_time_minutes` (int)

## How to run

1. Clone the repo:

   git clone https://github.com/shuchi10gupta-hub/chefmate-app.git
    cd chefmate-app

2. Install dependencies:

   pip install -r requirements.txt

3. Run the app:

   python app.py

## Known Limitations

This app is intentionally bare-bone and does not include:

- No search, filtering, or sorting
- No pagination
- No meal planning calendar
- No grocery list aggregation
- No input validation (empty titles, negative prep times, empty ingredients are all accepted)
