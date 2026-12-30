from flask import Flask, render_template, request, redirect, url_for

from models import get_conn, init_db

app = Flask(__name__)

# Initialize the SQLite db on first run
init_db()


@app.route("/", methods=["GET"])
def index():
    q = request.args.get("q", "")
    sql = "SELECT id, title, ingredients, instructions, prep_time_minutes FROM recipes"
    params = ()
    if q.strip():
        # Escape the LIKE wildcards (and the escape character) so they match literally.
        escaped = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        pattern = f"%{escaped}%"
        sql += (
            " WHERE LOWER(title) LIKE LOWER(?) ESCAPE '\\'"
            " OR LOWER(ingredients) LIKE LOWER(?) ESCAPE '\\'"
        )
        params = (pattern, pattern)

    conn = get_conn()
    recipes = conn.execute(sql, params).fetchall()
    conn.close()
    return render_template("index.html", recipes=recipes, q=q)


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
