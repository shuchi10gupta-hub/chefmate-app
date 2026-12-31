from flask import Flask, render_template, request, redirect, url_for

from models import get_conn, init_db

app = Flask(__name__)

# Initialize the SQLite db on first run
init_db()


@app.route("/", methods=["GET"])
def index():
    sort = request.args.get("sort")
    if sort not in {"prep_time_asc", "prep_time_desc"}:
        sort = None

    base_query = "SELECT id, title, ingredients, instructions, prep_time_minutes FROM recipes"

    # Optional ORDER BY
    # Numeric-safe ordering:
    # - Cast numeric values to integer for sorting
    # - Push missing/blank/non-numeric values to the bottom for both ASC and DESC
    order_by = ""
    if sort in {"prep_time_asc", "prep_time_desc"}:
        direction = "ASC" if sort == "prep_time_asc" else "DESC"
        order_by = f"""
        ORDER BY
            CASE
                WHEN TRIM(COALESCE(prep_time_minutes, '')) != ''
                     AND NOT TRIM(prep_time_minutes) GLOB '*[^0-9]*'
                THEN 0 ELSE 1
            END ASC,
            CAST(prep_time_minutes AS INTEGER) {direction},
            id ASC
        """

    query = f"{base_query}{order_by}"

    conn = get_conn()
    recipes = conn.execute(query).fetchall()
    conn.close()
    return render_template("index.html", recipes=recipes, sort=sort)


@app.route("/add", methods=["GET"])
def add_recipe_form():
    return render_template("add_recipe.html")


@app.route("/add", methods=["POST"])
def add_recipe():
    title = request.form.get("title")
    ingredients = request.form.get("ingredients")
    instructions = request.form.get("instructions")
    prep_time_minutes = request.form.get("prep_time_minutes")

    conn = get_conn()
    with conn:
        conn.execute(
            "INSERT INTO recipes (title, ingredients, instructions, prep_time_minutes) VALUES (?, ?, ?, ?)",
            (title, ingredients, instructions, prep_time_minutes),
        )
    conn.close()
    return redirect(url_for("index"))


@app.route("/delete/", methods=["POST"])
def delete_recipe():
    recipe_id = request.form.get("id")
    conn = get_conn()
    with conn:
        conn.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    conn.close()
    return redirect(url_for("index"))



if __name__ == "__main__":
    app.run(debug=True)
